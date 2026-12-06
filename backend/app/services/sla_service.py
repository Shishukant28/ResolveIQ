"""
SLA Management Engine (Module 8).
"""
from datetime import datetime, timedelta
from typing import Any, Dict, Optional
from ..database.session import fetch_one, get_db_connection

DEFAULT_SLA_MINUTES = {
    "P1": {"response": 15, "resolution": 240},
    "P2": {"response": 60, "resolution": 480},
    "P3": {"response": 240, "resolution": 1440},
    "P4": {"response": 480, "resolution": 4320},
}

def compute_sla_deadlines(priority: str, created_at_dt: Optional[datetime] = None) -> Dict[str, Any]:
    now = created_at_dt or datetime.utcnow()
    with get_db_connection() as conn:
        policy = fetch_one(
            conn, "SELECT * FROM sla_policies WHERE priority_level = ? AND is_active = 1", (priority,)
        )
    if policy:
        resp_min = int(policy["response_time_minutes"])
        res_min = int(policy["resolution_time_minutes"])
        policy_id = int(policy["id"])
    else:
        cfg = DEFAULT_SLA_MINUTES.get(priority, DEFAULT_SLA_MINUTES["P3"])
        resp_min = cfg["response"]
        res_min = cfg["resolution"]
        policy_id = None

    resp_due = now + timedelta(minutes=resp_min)
    res_due = now + timedelta(minutes=res_min)
    return {
        "sla_policy_id": policy_id,
        "response_due_at": resp_due.strftime("%Y-%m-%d %H:%M:%S"),
        "resolution_due_at": res_due.strftime("%Y-%m-%d %H:%M:%S"),
        "response_time_minutes": resp_min,
        "resolution_time_minutes": res_min,
    }

def evaluate_ticket_sla_status(ticket: Dict[str, Any], reference_now: Optional[datetime] = None) -> Dict[str, Any]:
    now = reference_now or datetime.utcnow()
    status = ticket.get("status", "OPEN")
    try:
        res_due = datetime.strptime(ticket["resolution_due_at"][:19], "%Y-%m-%d %H:%M:%S")
        created = datetime.strptime(ticket["created_at"][:19], "%Y-%m-%d %H:%M:%S")
    except Exception:
        return {"sla_status": ticket.get("sla_status", "ON_TRACK"), "remaining_minutes": 120}

    if status in {"RESOLVED", "CLOSED"}:
        resolved_str = ticket.get("resolved_at") or ticket.get("updated_at")
        try:
            resolved_dt = datetime.strptime(resolved_str[:19], "%Y-%m-%d %H:%M:%S")
            final_state = "BREACHED" if resolved_dt > res_due else "MET"
        except Exception:
            final_state = "MET"
        return {"sla_status": final_state, "remaining_minutes": 0}

    total_seconds = max(60.0, (res_due - created).total_seconds())
    remaining_seconds = (res_due - now).total_seconds()
    remaining_minutes = int(remaining_seconds // 60)

    if remaining_seconds < 0:
        sla_state = "BREACHED"
    elif (remaining_seconds / total_seconds) <= 0.25:
        sla_state = "AT_RISK"
    else:
        sla_state = "ON_TRACK"

    return {
        "sla_status": sla_state,
        "remaining_minutes": remaining_minutes,
    }
