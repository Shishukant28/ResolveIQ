"""
Sliding-window rate limiter & upload sanitizer.
"""
import os
import re
import time
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple
from .config import settings

_AUTH_ATTEMPTS: Dict[str, List[float]] = defaultdict(list)

def check_rate_limit(client_key: str) -> Tuple[bool, int]:
    now = time.time()
    window = settings.AUTH_RATE_LIMIT_WINDOW_SECONDS
    max_attempts = settings.AUTH_RATE_LIMIT_ATTEMPTS
    timestamps = [ts for ts in _AUTH_ATTEMPTS[client_key] if now - ts < window]
    _AUTH_ATTEMPTS[client_key] = timestamps
    if len(timestamps) >= max_attempts:
        retry_after = int(window - (now - timestamps[0])) + 1
        return False, max(1, retry_after)
    _AUTH_ATTEMPTS[client_key].append(now)
    return True, 0

def reset_rate_limit(client_key: str) -> None:
    _AUTH_ATTEMPTS.pop(client_key, None)

def sanitize_filename(filename: str) -> str:
    clean = os.path.basename(filename or "upload.txt")
    clean = re.sub(r"[^A-Za-z0-9._-]", "_", clean)
    ext = Path(clean).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension '{ext}'")
    return clean
