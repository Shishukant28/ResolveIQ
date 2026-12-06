"""
Enterprise Security Module for ResolveIQ AI.
"""
import base64
import hashlib
import hmac
import json
import secrets
import time
from typing import Any, Dict, Optional
from .config import settings

def hash_password(password: str) -> str:
    if not password:
        raise ValueError("Password cannot be empty")
    salt = secrets.token_hex(16)
    iterations = 260000
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), iterations)
    return f"pbkdf2_sha256${iterations}${salt}${dk.hex()}"

def verify_password(plain_password: str, hashed_password: str) -> bool:
    if not plain_password or not hashed_password:
        return False
    try:
        if hashed_password.startswith("pbkdf2_sha256$"):
            _, iter_str, salt, stored_hex = hashed_password.split("$", 3)
            dk = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), int(iter_str))
            return hmac.compare_digest(dk.hex(), stored_hex)
        return False
    except Exception:
        return False

def _b64url_encode(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")

def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode((segment + padding).encode("ascii"))

def create_access_token(
    subject: str,
    user_id: int,
    role: str,
    portal_type: str,
    full_name: str,
    expires_delta_minutes: Optional[int] = None,
) -> str:
    now = int(time.time())
    exp_minutes = expires_delta_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES
    header = {"alg": settings.ALGORITHM, "typ": "JWT"}
    payload = {
        "sub": subject,
        "user_id": user_id,
        "role": role,
        "portal_type": portal_type,
        "full_name": full_name,
        "iat": now,
        "exp": now + (exp_minutes * 60),
        "jti": secrets.token_hex(8),
    }
    h_b64 = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    p_b64 = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{h_b64}.{p_b64}".encode("ascii")
    sig = hmac.new(settings.SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{h_b64}.{p_b64}.{_b64url_encode(sig)}"

def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            return None
        h_b64, p_b64, s_b64 = parts
        signing_input = f"{h_b64}.{p_b64}".encode("ascii")
        expected_sig = hmac.new(settings.SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
        if not hmac.compare_digest(expected_sig, _b64url_decode(s_b64)):
            return None
        payload = json.loads(_b64url_decode(p_b64).decode("utf-8"))
        if payload.get("exp", 0) < int(time.time()):
            return None
        return payload
    except Exception:
        return None

TECHNICAL_ROLES = {"Support Agent", "Technical Team Lead", "Administrator"}
ADMIN_ROLES = {"Administrator"}
LEAD_OR_ADMIN_ROLES = {"Technical Team Lead", "Administrator"}

def is_authorized_for_portal(user_role: str, requested_portal: str) -> bool:
    if requested_portal == "technical":
        return user_role in TECHNICAL_ROLES
    if requested_portal == "employee":
        return user_role in {"Employee", "Administrator"}
    return False
