from functools import wraps

import jwt
from flask import current_app, g, request

from app.errors import error_response


def token_required(f):
    """Run the route only if the request carries a valid Bearer token."""

    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return error_response(
                "TOKEN_MISSING", "Authentication token is required.", 401
            )

        token = auth_header.split(" ", 1)[1].strip()
        try:
            # decode() checks the signature and the exp claim for us.
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=[current_app.config["JWT_ALGORITHM"]],
                options={"require": ["exp", "sub"]},
            )
            g.current_user_id = int(payload["sub"])
            g.current_user_role = payload["role"]
        except jwt.ExpiredSignatureError:
            return error_response(
                "TOKEN_EXPIRED", "Authentication token has expired.", 401
            )
        except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
            return error_response(
                "TOKEN_INVALID", "Authentication token is invalid.", 401
            )

        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    """Allow admins only. Must sit below @token_required, which sets the role."""

    @wraps(f)
    def decorated(*args, **kwargs):
        if g.current_user_role != "admin":
            return error_response("FORBIDDEN", "Administrator access required.", 403)
        return f(*args, **kwargs)

    return decorated
