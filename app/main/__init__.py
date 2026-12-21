from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.auth_utils import admin_required, token_required
from app.errors import error_response
from app.extensions import db
from app.models import User
from app.validation import clean_username

main_bp = Blueprint("main", __name__)


@main_bp.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


@main_bp.route("/admin/ping", methods=["GET"])
@token_required
@admin_required
def admin_ping():
    return jsonify({"message": "admin ok"}), 200


@main_bp.route("/users/me", methods=["GET"])
@token_required
def get_my_profile():
    user = db.session.get(User, g.current_user_id)
    if user is None:
        return error_response("USER_NOT_FOUND", "User not found.", 404)
    return jsonify(user.to_dict()), 200


@main_bp.route("/users/me", methods=["PATCH"])
@token_required
def update_my_profile():
    user = db.session.get(User, g.current_user_id)
    if user is None:
        return error_response("USER_NOT_FOUND", "User not found.", 404)

    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not data:
        return error_response(
            "INVALID_INPUT", "A non-empty JSON object is required.", 400
        )
    if set(data) != {"username"}:
        # Rejecting role, id and the rest prevents mass assignment.
        return error_response(
            "UNEXPECTED_FIELD", "Only username can be updated.", 400
        )

    username, message = clean_username(data["username"])
    if message:
        return error_response("INVALID_USERNAME", message, 400)

    user.username = username
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return error_response(
            "USERNAME_EXISTS", "That username is already registered.", 409
        )
    return jsonify(user.to_dict()), 200
