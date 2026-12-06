"""
Centralized Enterprise Business Logic & API Controller for ResolveIQ AI.
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ..ai_engine.pipeline import nlp_engine
from ..core.config import settings
from ..core.rate_limit import check_rate_limit, reset_rate_limit, sanitize_filename
from ..core.security import (
    ADMIN_ROLES,
    LEAD_OR_ADMIN_ROLES,
    TECHNICAL_ROLES,
    create_access_token,
    decode_access_token,
    hash_password,
    is_authorized_for_portal,
    verify_password,
)
from ..database.session import execute_insert, fetch_all, fetch_one, get_db_connection
from ..reporting.report_generator import generate_excel_report, generate_pdf_report
from .kb_service import ingest_knowledge_document
from .sla_service import compute_sla_deadlines, evaluate_ticket_sla_status

class APIError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail

def log_audit_event(
    conn,
    actor_id: Optional[int],
    actor_email: str,
    actor_role: str,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    details: Optional[Dict[str, Any]] = None,
) -> None:
    execute_insert(
        conn,
        """
        INSERT INTO audit_logs (actor_id, actor_email, actor_role, action, resource_type, resource_id, details_json)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            actor_id,
            actor_email,
            actor_role,
            action,
            resource_type,
            str(resource_id or ""),
            json.dumps(details or {}),
        ),
    )

def get_current_user_from_token(auth_header: Optional[str]) -> Dict[str, Any]:
    if not auth_header or not auth_header.startswith("Bearer "):
        raise APIError(401, "Missing or invalid Authorization Bearer token.")
    token = auth_header.split(" ", 1)[1].strip()
    payload = decode_access_token(token)
    if not payload:
        raise APIError(401, "Expired or invalid authentication token.")
    with get_db_connection() as conn:
        user = fetch_one(
            conn,
            """
            SELECT u.*, r.name AS role_name, d.name AS department_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            LEFT JOIN departments d ON u.department_id = d.id
            WHERE u.id = ? AND u.is_active = 1
            """,
            (payload["user_id"],),
        )
    if not user:
        raise APIError(401, "User account is inactive or no longer exists.")
    return user

def require_roles(user: Dict[str, Any], allowed_roles: set) -> None:
    if user["role_name"] not in allowed_roles:
        raise APIError(
            403,
            f"Access Denied: Role '{user['role_name']}' is not authorized for this resource.",
        )

def register_employee(data: Dict[str, Any]) -> Dict[str, Any]:
    email = (data.get("email") or "").strip().lower()
    full_name = (data.get("full_name") or "").strip()
    password = data.get("password") or ""
    department_id = int(data.get("department_id") or 1)

    if len(email) < 5 or "@" not in email:
        raise APIError(400, "Please provide a valid corporate email address.")
    if len(password) < 6:
        raise APIError(400, "Password must be at least 6 characters long.")

    with get_db_connection() as conn:
        existing = fetch_one(conn, "SELECT id FROM users WHERE lower(email) = ?", (email,))
        if existing:
            raise APIError(409, "An account with this email address already exists.")
        emp_role = fetch_one(conn, "SELECT id, name FROM roles WHERE name = 'Employee'")
        role_id = emp_role["id"] if emp_role else 1
        pwd_hash = hash_password(password)
        user_id = execute_insert(
            conn,
            """
            INSERT INTO users (email, full_name, password_hash, role_id, department_id, portal_type, is_active)
            VALUES (?, ?, ?, ?, ?, 'employee', 1)
            """,
            (email, full_name, pwd_hash, role_id, department_id),
        )
        log_audit_event(conn, user_id, email, "Employee", "USER_REGISTERED", "users", str(user_id))

    token = create_access_token(
        subject=email,
        user_id=user_id,
        role="Employee",
        portal_type="employee",
        full_name=full_name,
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_id,
            "email": email,
            "full_name": full_name,
            "role": "Employee",
            "portal_type": "employee",
            "department_id": department_id,
        },
    }

def login_user(data: Dict[str, Any], client_ip: str = "127.0.0.1") -> Dict[str, Any]:
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    requested_portal = (data.get("portal_type") or "employee").strip().lower()

    allowed, retry_after = check_rate_limit(f"{client_ip}:{email}")
    if not allowed:
        raise APIError(429, f"Too many login attempts. Please wait {retry_after} seconds.")

    with get_db_connection() as conn:
        user = fetch_one(
            conn,
            """
            SELECT u.*, r.name AS role_name, d.name AS department_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            LEFT JOIN departments d ON u.department_id = d.id
            WHERE lower(u.email) = ?
            """,
            (email,),
        )
        if not user or not verify_password(password, user["password_hash"]):
            raise APIError(401, "Invalid email address or password.")
        if not user["is_active"]:
            raise APIError(403, "This user account has been deactivated by an administrator.")

        if not is_authorized_for_portal(user["role_name"], requested_portal):
            log_audit_event(
                conn,
                user["id"],
                email,
                user["role_name"],
                "UNAUTHORIZED_PORTAL_LOGIN_BLOCKED",
                "auth",
                requested_portal,
            )
            raise APIError(
                403,
                f"Portal Access Denied: Account role '{user['role_name']}' is not permitted to sign in through the '{requested_portal}' portal.",
            )

        reset_rate_limit(f"{client_ip}:{email}")
        now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("UPDATE users SET last_login_at = ? WHERE id = ?", (now_str, user["id"]))
        log_audit_event(
            conn, user["id"], email, user["role_name"], "USER_LOGIN_SUCCESS", "auth", requested_portal
        )

    token = create_access_token(
        subject=user["email"],
        user_id=user["id"],
        role=user["role_name"],
        portal_type=requested_portal,
        full_name=user["full_name"],
    )
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "email": user["email"],
            "full_name": user["full_name"],
            "role": user["role_name"],
            "portal_type": requested_portal,
            "department_id": user["department_id"],
            "department_name": user["department_name"] or "Engineering & Cloud",
            "avatar_color": user["avatar_color"],
        },
    }

def create_ticket(user: Dict[str, Any], data: Dict[str, Any]) -> Dict[str, Any]:
    subject = (data.get("subject") or "").strip()
    description = (data.get("description") or "").strip()
    if len(subject) < 5 or len(description) < 10:
        raise APIError(400, "Ticket subject (>=5 chars) and detailed description (>=10 chars) are required.")

    impact = data.get("impact") or "Individual"
    urgency = data.get("urgency") or "Medium"
    affected_device = data.get("affected_device") or "Windows 11 Enterprise Workstation"
    location = data.get("location") or "HQ - Tower A, Floor 4"
    department_name = data.get("department_name") or user.get("department_name") or "Engineering & Cloud"

    nlp_res = nlp_engine.full_complaint_analysis(subject, description, impact, urgency)
    cls_info = nlp_res["classification"]
    prio_info = nlp_res["priority"]
    sent_info = nlp_res["sentiment"]
    entities = nlp_res["entities"]
    summary = nlp_res["summary"]
    duplicates = nlp_res["duplicates"]
    kb_suggestions = nlp_res["knowledge_suggestions"]

    final_category = data.get("category_name") or cls_info["predicted_category"]
    final_subcategory = data.get("subcategory") or cls_info["predicted_subcategory"]
    final_priority = data.get("priority_override") or prio_info["recommended_priority"]
    user_overridden = 1 if (
        (data.get("category_name") and data.get("category_name") != cls_info["predicted_category"])
        or (data.get("priority_override") and data.get("priority_override") != prio_info["recommended_priority"])
    ) else 0

    now_dt = datetime.utcnow()
    now_str = now_dt.strftime("%Y-%m-%d %H:%M:%S")
    sla_info = compute_sla_deadlines(final_priority, now_dt)

    with get_db_connection() as conn:
        cat_row = fetch_one(conn, "SELECT id FROM categories WHERE name = ?", (final_category,))
        cat_id = cat_row["id"] if cat_row else None
        dept_row = fetch_one(conn, "SELECT id FROM departments WHERE name = ?", (department_name,))
        dept_id = dept_row["id"] if dept_row else user.get("department_id")

        count_row = fetch_one(conn, "SELECT COUNT(*) AS cnt FROM tickets")
        seq_num = 1001 + int(count_row["cnt"] if count_row else 0)
        ticket_number = f"RIQ-2026-{seq_num}"

        ticket_id = execute_insert(
            conn,
            """
            INSERT INTO tickets (
                ticket_number, subject, description, category_id, category_name, subcategory,
                department_id, department_name, affected_device, location, impact, urgency,
                priority, status, requester_id, ai_category, ai_subcategory, ai_priority,
                ai_confidence, ai_sentiment, ai_sentiment_score, ai_summary, ai_entities_json,
                sla_policy_id, response_due_at, resolution_due_at, sla_status, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'OPEN', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ON_TRACK', ?, ?)
            """,
            (
                ticket_number,
                subject,
                description,
                cat_id,
                final_category,
                final_subcategory,
                dept_id,
                department_name,
                affected_device,
                location,
                impact,
                urgency,
                final_priority,
                user["id"],
                cls_info["predicted_category"],
                cls_info["predicted_subcategory"],
                prio_info["recommended_priority"],
                cls_info["confidence"],
                sent_info["label"],
                sent_info["confidence"],
                summary,
                json.dumps(entities),
                sla_info["sla_policy_id"],
                sla_info["response_due_at"],
                sla_info["resolution_due_at"],
                now_str,
                now_str,
            ),
        )

        execute_insert(
            conn,
            """
            INSERT INTO ai_predictions (
                ticket_id, model_name, model_version, predicted_category, predicted_subcategory,
                category_confidence, predicted_priority, priority_confidence, sentiment_label,
                sentiment_score, entities_json, summary_text, all_model_scores_json, user_overridden
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                ticket_id,
                cls_info["model_name"],
                cls_info["model_version"],
                cls_info["predicted_category"],
                cls_info["predicted_subcategory"],
                cls_info["confidence"],
                prio_info["recommended_priority"],
                prio_info["confidence"],
                sent_info["label"],
                sent_info["confidence"],
                json.dumps(entities),
                summary,
                json.dumps(cls_info["all_models"]),
                user_overridden,
            ),
        )

        for dup in duplicates:
            execute_insert(
                conn,
                """
                INSERT INTO duplicate_matches (source_ticket_id, matched_ticket_id, similarity_score, status)
                VALUES (?, ?, ?, 'SUGGESTED')
                """,
                (ticket_id, dup["matched_ticket_id"], dup["similarity_score"]),
            )

        for sug in kb_suggestions:
            execute_insert(
                conn,
                """
                INSERT INTO ai_suggestions (ticket_id, document_id, chunk_id, suggestion_title, suggestion_text, relevance_score)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    sug["document_id"],
                    sug["chunk_id"],
                    f"{sug['doc_code']}: {sug['section_title']}",
                    sug["excerpt"],
                    sug["relevance_score"],
                ),
            )

        execute_insert(
            conn,
            """
            INSERT INTO sla_events (ticket_id, sla_policy_id, event_type, deadline_at, details)
            VALUES (?, ?, 'SLA_INITIALIZED', ?, ?)
            """,
            (
                ticket_id,
                sla_info["sla_policy_id"],
                sla_info["resolution_due_at"],
                f"SLA timer started for priority {final_priority}.",
            ),
        )
        execute_insert(
            conn,
            """
            INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason)
            VALUES (?, ?, 'TICKET_CREATED', NULL, 'OPEN', ?)
            """,
            (
                ticket_id,
                user["id"],
                f"Created via Employee Portal. AI classified as {cls_info['predicted_category']} with {prio_info['recommended_priority']} priority.",
            ),
        )
        log_audit_event(
            conn, user["id"], user["email"], user["role_name"], "TICKET_CREATED", "tickets", ticket_number
        )

    return get_ticket_detail(user, ticket_id)

def list_tickets(user: Dict[str, Any], filters: Dict[str, Any]) -> Dict[str, Any]:
    with get_db_connection() as conn:
        sql = """
            SELECT t.*, req.full_name AS requester_name, req.email AS requester_email,
                   ag.full_name AS assigned_agent_name
            FROM tickets t
            JOIN users req ON t.requester_id = req.id
            LEFT JOIN users ag ON t.assigned_agent_id = ag.id
            WHERE 1=1
        """
        params: list = []

        if user["role_name"] == "Employee":
            sql += " AND t.requester_id = ?"
            params.append(user["id"])

        if filters.get("status") and filters["status"] != "ALL":
            sql += " AND t.status = ?"
            params.append(filters["status"])
        if filters.get("priority") and filters["priority"] != "ALL":
            sql += " AND t.priority = ?"
            params.append(filters["priority"])
        if filters.get("category") and filters["category"] != "ALL":
            sql += " AND t.category_name = ?"
            params.append(filters["category"])
        if filters.get("department") and filters["department"] != "ALL":
            sql += " AND t.department_name = ?"
            params.append(filters["department"])
        if filters.get("assigned") == "me":
            sql += " AND t.assigned_agent_id = ?"
            params.append(user["id"])
        elif filters.get("assigned") == "unassigned":
            sql += " AND t.assigned_agent_id IS NULL"
        if filters.get("search"):
            q = f"%{filters['search'].strip()}%"
            sql += " AND (t.ticket_number LIKE ? OR t.subject LIKE ? OR t.description LIKE ?)"
            params.extend([q, q, q])

        sql += " ORDER BY t.id DESC"
        rows = fetch_all(conn, sql, tuple(params))

    for r in rows:
        sla_eval = evaluate_ticket_sla_status(r)
        r["sla_status"] = sla_eval["sla_status"]
        r["remaining_minutes"] = sla_eval["remaining_minutes"]
        try:
            r["ai_entities"] = json.loads(r.get("ai_entities_json") or "{}")
        except Exception:
            r["ai_entities"] = {}

    return {"total": len(rows), "items": rows}

def get_ticket_detail(user: Dict[str, Any], ticket_id: int) -> Dict[str, Any]:
    with get_db_connection() as conn:
        ticket = fetch_one(
            conn,
            """
            SELECT t.*, req.full_name AS requester_name, req.email AS requester_email,
                   ag.full_name AS assigned_agent_name, ag.email AS assigned_agent_email
            FROM tickets t
            JOIN users req ON t.requester_id = req.id
            LEFT JOIN users ag ON t.assigned_agent_id = ag.id
            WHERE t.id = ?
            """,
            (ticket_id,),
        )
        if not ticket:
            raise APIError(404, f"Ticket #{ticket_id} not found.")
        if user["role_name"] == "Employee" and ticket["requester_id"] != user["id"]:
            raise APIError(403, "Employees may only view their own submitted tickets.")

        if user["role_name"] == "Employee":
            comments = fetch_all(
                conn,
                """
                SELECT c.*, u.full_name AS author_name, r.name AS author_role
                FROM ticket_comments c
                JOIN users u ON c.author_id = u.id
                JOIN roles r ON u.role_id = r.id
                WHERE c.ticket_id = ? AND c.is_internal = 0
                ORDER BY c.id ASC
                """,
                (ticket_id,),
            )
        else:
            comments = fetch_all(
                conn,
                """
                SELECT c.*, u.full_name AS author_name, r.name AS author_role
                FROM ticket_comments c
                JOIN users u ON c.author_id = u.id
                JOIN roles r ON u.role_id = r.id
                WHERE c.ticket_id = ?
                ORDER BY c.id ASC
                """,
                (ticket_id,),
            )

        events = fetch_all(
            conn,
            """
            SELECT e.*, u.full_name AS actor_name
            FROM ticket_events e
            LEFT JOIN users u ON e.actor_id = u.id
            WHERE e.ticket_id = ?
            ORDER BY e.id ASC
            """,
            (ticket_id,),
        )
        prediction = fetch_one(
            conn, "SELECT * FROM ai_predictions WHERE ticket_id = ? ORDER BY id DESC LIMIT 1", (ticket_id,)
        )
        duplicates = fetch_all(
            conn,
            """
            SELECT dm.id AS match_id, dm.matched_ticket_id, dm.similarity_score, dm.status AS match_status,
                   t2.ticket_number, t2.subject, t2.status AS ticket_status, t2.priority,
                   u.full_name AS assigned_agent
            FROM duplicate_matches dm
            JOIN tickets t2 ON dm.matched_ticket_id = t2.id
            LEFT JOIN users u ON t2.assigned_agent_id = u.id
            WHERE dm.source_ticket_id = ?
            ORDER BY dm.similarity_score DESC
            """,
            (ticket_id,),
        )
        suggestions = fetch_all(
            conn,
            """
            SELECT s.*, d.doc_code, d.title AS doc_title, d.file_name, c.page_number, c.section_title
            FROM ai_suggestions s
            LEFT JOIN knowledge_documents d ON s.document_id = d.id
            LEFT JOIN document_chunks c ON s.chunk_id = c.id
            WHERE s.ticket_id = ?
            ORDER BY s.relevance_score DESC
            """,
            (ticket_id,),
        )

    sla_eval = evaluate_ticket_sla_status(ticket)
    ticket["sla_status"] = sla_eval["sla_status"]
    ticket["remaining_minutes"] = sla_eval["remaining_minutes"]
    try:
        ticket["ai_entities"] = json.loads(ticket.get("ai_entities_json") or "{}")
    except Exception:
        ticket["ai_entities"] = {}

    if prediction:
        try:
            prediction["all_models"] = json.loads(prediction.get("all_model_scores_json") or "{}")
        except Exception:
            prediction["all_models"] = {}

    ticket["comments"] = comments
    ticket["events"] = events
    ticket["ai_prediction_detail"] = prediction
    ticket["duplicates"] = duplicates
    ticket["ai_suggestions"] = suggestions
    return ticket

def update_ticket_by_agent(user: Dict[str, Any], ticket_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    require_roles(user, TECHNICAL_ROLES)
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    with get_db_connection() as conn:
        ticket = fetch_one(conn, "SELECT * FROM tickets WHERE id = ?", (ticket_id,))
        if not ticket:
            raise APIError(404, f"Ticket #{ticket_id} not found.")

        updates = ["updated_at = ?"]
        params: list = [now_str]

        if "assigned_agent_id" in data and data["assigned_agent_id"] is not None:
            new_agent_id = int(data["assigned_agent_id"])
            updates.append("assigned_agent_id = ?")
            params.append(new_agent_id)
            if not ticket["first_responded_at"]:
                updates.append("first_responded_at = ?")
                params.append(now_str)
            if ticket["status"] == "OPEN" and not data.get("status"):
                updates.append("status = 'ASSIGNED'")
                execute_insert(
                    conn,
                    "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'STATUS_CHANGED', 'OPEN', 'ASSIGNED', 'Ticket accepted by technical support agent')",
                    (ticket_id, user["id"]),
                )
            execute_insert(
                conn,
                "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'AGENT_ASSIGNED', ?, ?, 'Assigned in Technical Workspace')",
                (ticket_id, user["id"], str(ticket["assigned_agent_id"] or "Unassigned"), str(new_agent_id)),
            )

        new_status = data.get("status")
        if new_status and new_status != ticket["status"]:
            updates.append("status = ?")
            params.append(new_status)
            if new_status in {"ASSIGNED", "IN_PROGRESS"} and not ticket["first_responded_at"]:
                updates.append("first_responded_at = ?")
                params.append(now_str)
            if new_status == "RESOLVED":
                updates.append("resolved_at = ?")
                params.append(now_str)
            if new_status == "CLOSED":
                updates.append("closed_at = ?")
                params.append(now_str)
            execute_insert(
                conn,
                "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'STATUS_CHANGED', ?, ?, ?)",
                (ticket_id, user["id"], ticket["status"], new_status, data.get("resolution_notes") or "Lifecycle status updated"),
            )

        new_prio = data.get("priority")
        if new_prio and new_prio != ticket["priority"]:
            reason = (data.get("priority_reason") or "Operational triage adjustment").strip()
            sla_new = compute_sla_deadlines(new_prio)
            updates.extend(["priority = ?", "response_due_at = ?", "resolution_due_at = ?"])
            params.extend([new_prio, sla_new["response_due_at"], sla_new["resolution_due_at"]])
            execute_insert(
                conn,
                "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'PRIORITY_CHANGED', ?, ?, ?)",
                (ticket_id, user["id"], ticket["priority"], new_prio, reason),
            )

        if data.get("resolution_notes"):
            updates.append("resolution_notes = ?")
            params.append(data["resolution_notes"].strip())

        if data.get("is_escalated") is True and not ticket["is_escalated"]:
            updates.append("is_escalated = 1")
            execute_insert(
                conn,
                "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'TICKET_ESCALATED', '0', '1', ?)",
                (ticket_id, user["id"], data.get("priority_reason") or "Escalated to Tier-3 / Technical Team Lead"),
            )

        params.append(ticket_id)
        conn.execute(f"UPDATE tickets SET {', '.join(updates)} WHERE id = ?", tuple(params))
        log_audit_event(
            conn, user["id"], user["email"], user["role_name"], "TICKET_UPDATED", "tickets", ticket["ticket_number"], data
        )

    return get_ticket_detail(user, ticket_id)

def add_ticket_comment(user: Dict[str, Any], ticket_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    body = (data.get("body") or "").strip()
    if len(body) < 2:
        raise APIError(400, "Comment body cannot be empty.")
    is_internal = 1 if (data.get("is_internal") and user["role_name"] in TECHNICAL_ROLES) else 0
    now_str = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

    with get_db_connection() as conn:
        ticket = fetch_one(conn, "SELECT * FROM tickets WHERE id = ?", (ticket_id,))
        if not ticket:
            raise APIError(404, "Ticket not found.")
        if user["role_name"] == "Employee" and ticket["requester_id"] != user["id"]:
            raise APIError(403, "You can only comment on your own tickets.")

        execute_insert(
            conn,
            "INSERT INTO ticket_comments (ticket_id, author_id, body, is_internal, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (ticket_id, user["id"], body, is_internal, now_str, now_str),
        )
        if user["role_name"] in TECHNICAL_ROLES and not ticket["first_responded_at"]:
            conn.execute("UPDATE tickets SET first_responded_at = ?, updated_at = ? WHERE id = ?", (now_str, now_str, ticket_id))
        else:
            conn.execute("UPDATE tickets SET updated_at = ? WHERE id = ?", (now_str, ticket_id))

        execute_insert(
            conn,
            "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, ?, NULL, ?, ?)",
            (
                ticket_id,
                user["id"],
                "INTERNAL_NOTE_ADDED" if is_internal else "COMMENT_ADDED",
                body[:80],
                f"Posted by {user['full_name']} ({user['role_name']})",
            ),
        )
    return get_ticket_detail(user, ticket_id)

def submit_ticket_feedback(user: Dict[str, Any], ticket_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    rating = int(data.get("rating") or 5)
    comment = (data.get("comment") or "").strip()
    with get_db_connection() as conn:
        ticket = fetch_one(conn, "SELECT * FROM tickets WHERE id = ?", (ticket_id,))
        if not ticket or ticket["requester_id"] != user["id"]:
            raise APIError(403, "Only the ticket requester can submit resolution feedback.")
        conn.execute(
            "UPDATE tickets SET feedback_rating = ?, feedback_comment = ?, status = 'CLOSED', closed_at = datetime('now') WHERE id = ?",
            (rating, comment, ticket_id),
        )
        execute_insert(
            conn,
            "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'FEEDBACK_SUBMITTED', ?, 'CLOSED', ?)",
            (ticket_id, user["id"], ticket["status"], f"Rated {rating}/5 stars: {comment}"),
        )
    return get_ticket_detail(user, ticket_id)

def handle_duplicate_action(user: Dict[str, Any], ticket_id: int, data: Dict[str, Any]) -> Dict[str, Any]:
    require_roles(user, TECHNICAL_ROLES)
    match_id = int(data.get("match_id") or 0)
    action = data.get("action") or "LINKED"
    with get_db_connection() as conn:
        match = fetch_one(conn, "SELECT * FROM duplicate_matches WHERE id = ? AND source_ticket_id = ?", (match_id, ticket_id))
        if not match:
            raise APIError(404, "Duplicate match record not found.")
        conn.execute(
            "UPDATE duplicate_matches SET status = ?, reviewed_by = ?, updated_at = datetime('now') WHERE id = ?",
            (action, user["id"], match_id),
        )
        if action == "MERGED":
            conn.execute(
                "UPDATE tickets SET merged_into_ticket_id = ?, status = 'CLOSED', resolution_notes = ? WHERE id = ?",
                (match["matched_ticket_id"], f"Merged into duplicate ticket ID #{match['matched_ticket_id']}.", ticket_id),
            )
        execute_insert(
            conn,
            "INSERT INTO ticket_events (ticket_id, actor_id, event_type, old_value, new_value, reason) VALUES (?, ?, 'DUPLICATE_REVIEWED', 'SUGGESTED', ?, ?)",
            (ticket_id, user["id"], action, f"Duplicate match #{match_id} marked as {action}"),
        )
    return get_ticket_detail(user, ticket_id)

def get_analytics_dashboard(user: Dict[str, Any]) -> Dict[str, Any]:
    with get_db_connection() as conn:
        all_tickets = fetch_all(conn, "SELECT * FROM tickets")
        by_category = fetch_all(
            conn, "SELECT category_name AS name, COUNT(*) AS count FROM tickets GROUP BY category_name ORDER BY count DESC"
        )
        by_priority = fetch_all(
            conn, "SELECT priority AS name, COUNT(*) AS count FROM tickets GROUP BY priority ORDER BY priority ASC"
        )
        by_department = fetch_all(
            conn, "SELECT department_name AS name, COUNT(*) AS count FROM tickets GROUP BY department_name ORDER BY count DESC"
        )
        by_status = fetch_all(
            conn, "SELECT status AS name, COUNT(*) AS count FROM tickets GROUP BY status"
        )
        agent_workload = fetch_all(
            conn,
            """
            SELECT u.full_name AS agent_name,
                   COUNT(t.id) AS total_assigned,
                   SUM(CASE WHEN t.status IN ('RESOLVED','CLOSED') THEN 1 ELSE 0 END) AS resolved_count,
                   SUM(CASE WHEN t.status IN ('ASSIGNED','IN_PROGRESS','PENDING_USER') THEN 1 ELSE 0 END) AS active_count
            FROM users u
            JOIN roles r ON u.role_id = r.id
            LEFT JOIN tickets t ON t.assigned_agent_id = u.id
            WHERE r.name IN ('Support Agent', 'Technical Team Lead')
            GROUP BY u.id
            ORDER BY total_assigned DESC
            """,
        )
        models = fetch_all(conn, "SELECT * FROM model_registry ORDER BY id ASC")

    total = len(all_tickets)
    open_cnt = sum(1 for t in all_tickets if t["status"] == "OPEN")
    unassigned_cnt = sum(1 for t in all_tickets if not t["assigned_agent_id"] and t["status"] not in {"RESOLVED", "CLOSED"})
    assigned_cnt = sum(1 for t in all_tickets if t["assigned_agent_id"] and t["status"] not in {"RESOLVED", "CLOSED"})
    in_prog_cnt = sum(1 for t in all_tickets if t["status"] in {"ASSIGNED", "IN_PROGRESS", "PENDING_USER"})
    resolved_cnt = sum(1 for t in all_tickets if t["status"] in {"RESOLVED", "CLOSED"})
    critical_cnt = sum(1 for t in all_tickets if t["priority"] == "P1")
    escalated_cnt = sum(1 for t in all_tickets if t["is_escalated"])

    sla_states = {"ON_TRACK": 0, "AT_RISK": 0, "BREACHED": 0, "MET": 0}
    for t in all_tickets:
        st = evaluate_ticket_sla_status(t)["sla_status"]
        sla_states[st] = sla_states.get(st, 0) + 1

    compliance_rate = round(
        ((sla_states["ON_TRACK"] + sla_states["MET"]) / max(1, total)) * 100, 1
    )

    return {
        "kpis": {
            "total_tickets": total,
            "open_tickets": open_cnt,
            "unassigned_tickets": unassigned_cnt,
            "assigned_tickets": assigned_cnt,
            "in_progress_tickets": in_prog_cnt,
            "resolved_tickets": resolved_cnt,
            "critical_tickets": critical_cnt,
            "escalated_tickets": escalated_cnt,
            "sla_at_risk": sla_states["AT_RISK"],
            "sla_breached": sla_states["BREACHED"],
            "sla_compliance_rate": compliance_rate,
        },
        "charts": {
            "by_category": by_category,
            "by_priority": by_priority,
            "by_department": by_department,
            "by_status": by_status,
            "sla_breakdown": [{"name": k, "count": v} for k, v in sla_states.items()],
            "agent_workload": agent_workload,
        },
        "models": models,
    }

def get_admin_overview(user: Dict[str, Any]) -> Dict[str, Any]:
    require_roles(user, ADMIN_ROLES)
    with get_db_connection() as conn:
        users = fetch_all(
            conn,
            """
            SELECT u.id, u.email, u.full_name, u.portal_type, u.is_active, u.last_login_at, u.created_at,
                   r.name AS role_name, d.name AS department_name
            FROM users u
            JOIN roles r ON u.role_id = r.id
            LEFT JOIN departments d ON u.department_id = d.id
            ORDER BY u.id ASC
            """,
        )
        roles = fetch_all(conn, "SELECT * FROM roles ORDER BY id ASC")
        departments = fetch_all(conn, "SELECT * FROM departments ORDER BY id ASC")
        categories = fetch_all(conn, "SELECT * FROM categories ORDER BY id ASC")
        sla_policies = fetch_all(conn, "SELECT * FROM sla_policies ORDER BY id ASC")
        models = fetch_all(conn, "SELECT * FROM model_registry ORDER BY id ASC")
        audit_logs = fetch_all(conn, "SELECT * FROM audit_logs ORDER BY id DESC LIMIT 100")
        kb_docs = fetch_all(conn, "SELECT * FROM knowledge_documents ORDER BY id ASC")

    return {
        "users": users,
        "roles": roles,
        "departments": departments,
        "categories": categories,
        "sla_policies": sla_policies,
        "models": models,
        "audit_logs": audit_logs,
        "knowledge_documents": kb_docs,
    }
