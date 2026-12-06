"""
ResolveIQ AI - Main Backend Application Entry Point.
"""
import json
from datetime import datetime
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from .ai_engine.pipeline import nlp_engine
from .core.config import settings
from .core.rate_limit import sanitize_filename
from .core.security import ADMIN_ROLES, LEAD_OR_ADMIN_ROLES, TECHNICAL_ROLES
from .database.session import execute_insert, fetch_all, fetch_one, get_db_connection, init_db
from .reporting.report_generator import generate_excel_report, generate_pdf_report
from .services.app_controller import (
    APIError,
    add_ticket_comment,
    create_ticket,
    get_admin_overview,
    get_analytics_dashboard,
    get_current_user_from_token,
    get_ticket_detail,
    handle_duplicate_action,
    list_tickets,
    log_audit_event,
    login_user,
    register_employee,
    require_roles,
    submit_ticket_feedback,
    update_ticket_by_agent,
)
from .services.kb_service import ingest_knowledge_document
from .services.chatbot_service import (
    ensure_chatbot_tables,
    get_conversation,
    get_learning_stats,
    list_conversations,
    send_chat_message,
    submit_chat_feedback,
)
from .services.seed_runbooks import seed_support_runbooks

def dispatch_api_request(
    method: str,
    path: str,
    headers: Optional[Dict[str, str]] = None,
    query_params: Optional[Dict[str, str]] = None,
    body: Optional[Any] = None,
) -> Tuple[int, Any, Dict[str, str]]:
    hdrs = {k.lower(): v for k, v in (headers or {}).items()}
    auth_header = hdrs.get("authorization")
    q = query_params or {}
    data = body if isinstance(body, dict) else {}

    try:
        if method == "GET" and path in {"/", "/api/v1/health"}:
            return 200, {
                "status": "healthy",
                "service": settings.PROJECT_NAME,
                "version": settings.VERSION,
                "tagline": settings.TAGLINE,
                "external_apis_used": False,
            }, {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/auth/register":
            return 201, register_employee(data), {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/auth/login":
            return 200, login_user(data), {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/auth/me":
            user = get_current_user_from_token(auth_header)
            return 200, {
                "id": user["id"],
                "email": user["email"],
                "full_name": user["full_name"],
                "role": user["role_name"],
                "portal_type": user["portal_type"],
                "department_id": user["department_id"],
                "department_name": user["department_name"],
            }, {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/meta/options":
            with get_db_connection() as conn:
                cats = fetch_all(conn, "SELECT * FROM categories ORDER BY id ASC")
                depts = fetch_all(conn, "SELECT * FROM departments ORDER BY id ASC")
                agents = fetch_all(
                    conn,
                    """
                    SELECT u.id, u.full_name, u.email, r.name AS role_name
                    FROM users u JOIN roles r ON u.role_id = r.id
                    WHERE r.name IN ('Support Agent', 'Technical Team Lead') AND u.is_active = 1
                    """,
                )
                slas = fetch_all(conn, "SELECT * FROM sla_policies ORDER BY id ASC")
            for c in cats:
                c["subcategories"] = json.loads(c.get("subcategories_json") or "[]")
            return 200, {
                "categories": cats,
                "departments": depts,
                "agents": agents,
                "sla_policies": slas,
            }, {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/tickets/analyze-preview":
            _ = get_current_user_from_token(auth_header)
            analysis = nlp_engine.full_complaint_analysis(
                subject=data.get("subject", ""),
                description=data.get("description", ""),
                impact=data.get("impact", "Individual"),
                urgency=data.get("urgency", "Medium"),
            )
            return 200, analysis, {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/tickets":
            user = get_current_user_from_token(auth_header)
            created = create_ticket(user, data)
            return 201, created, {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/tickets":
            user = get_current_user_from_token(auth_header)
            return 200, list_tickets(user, q), {"Content-Type": "application/json"}

        if path.startswith("/api/v1/tickets/"):
            parts = [p for p in path.split("/") if p]
            if len(parts) == 4 and parts[3].isdigit():
                tid = int(parts[3])
                user = get_current_user_from_token(auth_header)
                if method == "GET":
                    return 200, get_ticket_detail(user, tid), {"Content-Type": "application/json"}
                if method in {"PATCH", "PUT"}:
                    return 200, update_ticket_by_agent(user, tid, data), {"Content-Type": "application/json"}
            elif len(parts) == 5 and parts[3].isdigit():
                tid = int(parts[3])
                action_segment = parts[4]
                user = get_current_user_from_token(auth_header)
                if method == "POST" and action_segment == "comments":
                    return 201, add_ticket_comment(user, tid, data), {"Content-Type": "application/json"}
                if method == "POST" and action_segment == "feedback":
                    return 200, submit_ticket_feedback(user, tid, data), {"Content-Type": "application/json"}
                if method == "POST" and action_segment == "duplicates":
                    return 200, handle_duplicate_action(user, tid, data), {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/knowledge/documents":
            _ = get_current_user_from_token(auth_header)
            with get_db_connection() as conn:
                docs = fetch_all(conn, "SELECT * FROM knowledge_documents WHERE is_active = 1 ORDER BY id ASC")
            return 200, {"items": docs}, {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/knowledge/ask":
            _ = get_current_user_from_token(auth_header)
            question = (data.get("question") or "").strip()
            if len(question) < 3:
                raise APIError(400, "Please enter a valid troubleshooting question.")
            res = nlp_engine.retrieve_knowledge(
                question,
                category_filter=data.get("category_filter"),
                top_k=int(data.get("top_k") or 4),
            )
            return 200, res, {"Content-Type": "application/json"}

        # Offline conversational assistant (local RAG + feedback-trained bandit).
        if method == "POST" and path == "/api/v1/chatbot/message":
            user = get_current_user_from_token(auth_header)
            try:
                result = send_chat_message(user, data)
            except ValueError as exc:
                raise APIError(400, str(exc))
            except PermissionError as exc:
                raise APIError(403, str(exc))
            return 200, result, {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/chatbot/feedback":
            user = get_current_user_from_token(auth_header)
            try:
                result = submit_chat_feedback(user, data)
            except ValueError as exc:
                raise APIError(400, str(exc))
            except PermissionError as exc:
                raise APIError(403, str(exc))
            return 200, result, {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/chatbot/conversations":
            user = get_current_user_from_token(auth_header)
            return 200, list_conversations(user), {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/chatbot/learning-stats":
            user = get_current_user_from_token(auth_header)
            return 200, get_learning_stats(user), {"Content-Type": "application/json"}

        if method == "GET" and path.startswith("/api/v1/chatbot/conversations/"):
            user = get_current_user_from_token(auth_header)
            conversation_id = path.rsplit("/", 1)[-1]
            try:
                result = get_conversation(user, conversation_id)
            except PermissionError as exc:
                raise APIError(403, str(exc))
            return 200, result, {"Content-Type": "application/json"}

        if method == "POST" and path == "/api/v1/knowledge/upload":
            user = get_current_user_from_token(auth_header)
            require_roles(user, TECHNICAL_ROLES)
            file_name = sanitize_filename(data.get("file_name") or "runbook.txt")
            title = (data.get("title") or file_name).strip()
            category = data.get("category") or "Network"
            content_text = data.get("content") or ""
            target_path = settings.KB_DOCS_DIR / file_name
            if content_text and file_name.endswith(".txt"):
                target_path.write_text(content_text, encoding="utf-8")
            doc_code = data.get("doc_code") or f"KB-{int(datetime.utcnow().timestamp()) % 10000:04d}"
            doc_id = ingest_knowledge_document(doc_code, title, category, target_path, uploaded_by=user["id"])
            return 201, {"id": doc_id, "doc_code": doc_code, "title": title}, {"Content-Type": "application/json"}

        if method == "GET" and path == "/api/v1/analytics/dashboard":
            user = get_current_user_from_token(auth_header)
            require_roles(user, TECHNICAL_ROLES)
            return 200, get_analytics_dashboard(user), {"Content-Type": "application/json"}

        if method == "GET" and path.startswith("/api/v1/analytics/reports/"):
            user = get_current_user_from_token(auth_header)
            require_roles(user, TECHNICAL_ROLES)
            report_type = path.split("/api/v1/analytics/reports/", 1)[1].strip("/")
            fmt = (q.get("format") or "pdf").lower()
            cat_filter = q.get("category")
            dept_filter = q.get("department")
            if fmt == "xlsx":
                file_path = generate_excel_report(report_type, cat_filter, dept_filter)
                mime = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            else:
                file_path = generate_pdf_report(report_type, cat_filter, dept_filter)
                mime = "application/pdf"
            return 200, file_path.read_bytes(), {
                "Content-Type": mime,
                "Content-Disposition": f'attachment; filename="{file_path.name}"',
            }

        if method == "GET" and path == "/api/v1/admin/overview":
            user = get_current_user_from_token(auth_header)
            return 200, get_admin_overview(user), {"Content-Type": "application/json"}

        if method == "PATCH" and path.startswith("/api/v1/admin/sla/"):
            user = get_current_user_from_token(auth_header)
            require_roles(user, ADMIN_ROLES)
            sla_id = int(path.split("/api/v1/admin/sla/", 1)[1])
            with get_db_connection() as conn:
                conn.execute(
                    "UPDATE sla_policies SET response_time_minutes = ?, resolution_time_minutes = ?, updated_at = datetime('now') WHERE id = ?",
                    (int(data["response_time_minutes"]), int(data["resolution_time_minutes"]), sla_id),
                )
                log_audit_event(conn, user["id"], user["email"], user["role_name"], "SLA_POLICY_UPDATED", "sla_policies", str(sla_id), data)
            return 200, {"status": "updated", "sla_id": sla_id}, {"Content-Type": "application/json"}

        if method == "PATCH" and path.startswith("/api/v1/admin/users/"):
            user = get_current_user_from_token(auth_header)
            require_roles(user, ADMIN_ROLES)
            target_uid = int(path.split("/api/v1/admin/users/", 1)[1])
            with get_db_connection() as conn:
                if "is_active" in data:
                    conn.execute("UPDATE users SET is_active = ? WHERE id = ?", (1 if data["is_active"] else 0, target_uid))
                log_audit_event(conn, user["id"], user["email"], user["role_name"], "USER_STATUS_UPDATED", "users", str(target_uid), data)
            return 200, {"status": "updated", "user_id": target_uid}, {"Content-Type": "application/json"}

        return 404, {"detail": f"Endpoint {method} {path} not found."}, {"Content-Type": "application/json"}

    except APIError as err:
        return err.status_code, {"detail": err.detail}, {"Content-Type": "application/json"}
    except Exception as exc:
        return 500, {"detail": f"Internal server error: {str(exc)}"}, {"Content-Type": "application/json"}

class LocalResponse:
    def __init__(self, status_code: int, payload: Any, headers: Dict[str, str]):
        self.status_code = status_code
        self._payload = payload
        self.headers = headers
        self.content = payload if isinstance(payload, bytes) else json.dumps(payload).encode("utf-8")

    def json(self) -> Any:
        if isinstance(self._payload, bytes):
            return json.loads(self._payload.decode("utf-8"))
        return self._payload

class LocalTestClient:
    def request(
        self,
        method: str,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        json_body: Optional[Any] = None,
        params: Optional[Dict[str, str]] = None,
    ) -> LocalResponse:
        parsed = urllib.parse.urlparse(url)
        q = dict(urllib.parse.parse_qsl(parsed.query))
        if params:
            q.update({k: str(v) for k, v in params.items()})
        code, payload, resp_headers = dispatch_api_request(
            method.upper(), parsed.path, headers=headers, query_params=q, body=json_body
        )
        return LocalResponse(code, payload, resp_headers)

    def get(self, url: str, headers: Optional[Dict[str, str]] = None, params: Optional[Dict[str, str]] = None) -> LocalResponse:
        return self.request("GET", url, headers=headers, params=params)

    def post(self, url: str, json: Optional[Any] = None, headers: Optional[Dict[str, str]] = None) -> LocalResponse:
        return self.request("POST", url, headers=headers, json_body=json)

    def patch(self, url: str, json: Optional[Any] = None, headers: Optional[Dict[str, str]] = None) -> LocalResponse:
        return self.request("PATCH", url, headers=headers, json_body=json)


# FastAPI/ASGI adapter for the project's existing request dispatcher.
# The original application logic is implemented in dispatch_api_request();
# this adapter exposes it over HTTP for Uvicorn and the React frontend.
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Local AI-powered IT service desk and knowledge management API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def initialize_database() -> None:
    # The supplied ZIP includes a pre-seeded SQLite database. This also
    # creates the schema if the database file is missing.
    init_db()
    ensure_chatbot_tables()
    # Add the built-in beginner-to-advanced support runbooks once; existing KB data is preserved.
    seed_support_runbooks()

async def _handle_http_request(request: Request) -> Response:
    try:
        body = await request.json() if request.method in {"POST", "PUT", "PATCH"} else None
    except Exception:
        body = None

    status_code, payload, response_headers = dispatch_api_request(
        request.method.upper(),
        request.url.path,
        headers=dict(request.headers),
        query_params=dict(request.query_params),
        body=body,
    )

    headers = {
        key: value
        for key, value in response_headers.items()
        if key.lower() != "content-type"
    }
    if isinstance(payload, bytes):
        return Response(
            content=payload,
            status_code=status_code,
            headers=headers,
            media_type=response_headers.get("Content-Type", "application/octet-stream"),
        )
    return JSONResponse(
        content=payload,
        status_code=status_code,
        headers=headers,
    )

@app.api_route("/", methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"])
async def root_endpoint(request: Request) -> Response:
    return await _handle_http_request(request)

@app.api_route(
    "/{full_path:path}",
    methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
)
async def catch_all_endpoint(full_path: str, request: Request) -> Response:
    return await _handle_http_request(request)
