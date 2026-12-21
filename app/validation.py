"""Checks on client input. Each function returns (clean_value, error_message)."""

from datetime import date

ASSIGNMENT_FIELDS = {"title", "description", "due_date", "completed"}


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


def clean_assignment(data, title_required):
    """Check an assignment body. Create needs a title; update does not."""
    if not isinstance(data, dict) or not data:
        return None, "A non-empty JSON object is required."
    if not set(data) <= ASSIGNMENT_FIELDS:
        # This also rejects user_id: ownership only ever comes from the token.
        return None, "Only title, description, due_date and completed are accepted."
    if title_required and "title" not in data:
        return None, "title is required."

    clean = {}

    if "title" in data:
        title = data["title"]
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 150:
            return None, "title must be 1 to 150 characters."
        clean["title"] = title.strip()

    if "description" in data:
        description = data["description"]
        if description is not None and not isinstance(description, str):
            return None, "description must be a string or null."
        clean["description"] = description

    if "due_date" in data:
        due_date = data["due_date"]
        if due_date is not None:
            try:
                due_date = date.fromisoformat(due_date)
            except (TypeError, ValueError):
                return None, "due_date must look like 2026-12-31, or be null."
        clean["due_date"] = due_date

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            return None, "completed must be true or false."
        clean["completed"] = data["completed"]

    return clean, None
