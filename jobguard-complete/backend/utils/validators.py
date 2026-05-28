# ============================================================
#  utils/validators.py — Input Validation Helpers
# ============================================================

import re


def validate_email(email: str) -> bool:
    """Check if the email format is valid."""
    pattern = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
    return bool(re.match(pattern, email))


def validate_password(password: str) -> bool:
    """Password must be at least 8 characters."""
    return len(password) >= 8


def sanitize_text(text: str, max_length: int = 5000) -> str:
    """Strip and truncate input text."""
    return text.strip()[:max_length]
