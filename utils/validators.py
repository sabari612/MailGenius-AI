"""Input validation utilities."""

import re
from typing import Optional


EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")


def is_valid_email(email: str) -> bool:
    """Validate email address format."""
    if not email or not email.strip():
        return False
    return bool(EMAIL_REGEX.match(email.strip()))


def validate_required_text(text: str, field_name: str, min_length: int = 1) -> Optional[str]:
    """
    Validate required text input.

    Returns error message if invalid, None if valid.
    """
    if not text or not text.strip():
        return f"{field_name} is required."
    if len(text.strip()) < min_length:
        return f"{field_name} must be at least {min_length} characters."
    return None


def sanitize_filename(name: str) -> str:
    """Remove unsafe characters from filenames."""
    sanitized = re.sub(r'[<>:"/\\|?*]', "_", name.strip())
    return sanitized[:100] if sanitized else "untitled"
