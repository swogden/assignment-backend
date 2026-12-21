from datetime import datetime, timedelta, timezone

import jwt
from flask import Blueprint, current_app, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.errors import error_response
from app.extensions import db
from app.models import User
from app.validation import check_password, clean_username

auth_bp = Blueprint("auth", __name__)


def read_credentials():
    """Read a JSON body with exactly username and password.

    Returns (data, None) on success or (None, error response) on failure.
    """
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return None, error_response(
            "INVALID_JSON", "A valid JSON object is required.", 400
        )
    for field in ("username", "password"):
        if field not in data:
            return None, error_response(
                "MISSING_FIELD", f"{field.capitalize()} is required.", 400
            )
    if set(data) != {"username", "password"}:
        return None, error_response(
            "UNEXPECTED_FIELD", "Only username and password are accepted.", 400
        )
    return data, None


@auth_bp.route("/register", methods=["POST"])
def register():
    data, error = read_credentials()
    if error:
        return error

    username, message = clean_username(data["username"])
    if message:
        return error_response("INVALID_USERNAME", message, 400)

    password, message = check_password(data["password"])
    if message:
        return error_response("INVALID_PASSWORD", message, 400)

    user = User(username=username, password_hash=generate_password_hash(password))
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        # The UNIQUE constraint decides, so two requests at once cannot both win.
        db.session.rollback()
        return error_response(
            "USERNAME_EXISTS", "That username is already registered.", 409
        )

    return jsonify(user.to_dict()), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data, error = read_credentials()
    if error:
        return error

    username, password = data["username"], data["password"]
    if not isinstance(username, str) or not isinstance(password, str):
        return error_response(
            "INVALID_INPUT", "Username and password must be strings.", 400
        )

    user = User.query.filter_by(username=username.strip()).first()
    if user is None or not check_password_hash(user.password_hash, password):
        # Same answer for both cases, so nobody can tell which usernames exist.
        return error_response(
            "INVALID_CREDENTIALS", "Invalid username or password.", 401
        )

    lifetime = timedelta(seconds=current_app.config["JWT_ACCESS_TOKEN_EXPIRES"])
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": datetime.now(timezone.utc) + lifetime,
    }
    token = jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm=current_app.config["JWT_ALGORITHM"],
    )
    return jsonify({"access_token": token, "token_type": "Bearer"}), 200
