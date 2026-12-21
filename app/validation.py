"""Checks on client input. Each function returns (clean_value, error_message)."""


def clean_username(value):
    if not isinstance(value, str):
        return None, "Username must be a string."
    value = value.strip()
    if not 3 <= len(value) <= 80:
        return None, "Username must be between 3 and 80 characters."
    return value, None


def check_password(value):
    """Passwords are never trimmed or changed, only checked."""
    if not isinstance(value, str):
        return None, "Password must be a string."
    if not 8 <= len(value) <= 128:
        return None, "Password must be between 8 and 128 characters."
    return value, None
