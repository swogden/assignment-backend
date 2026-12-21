from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import IntegrityError

from app.auth_utils import admin_required, token_required
from app.errors import error_response
from app.extensions import db
from app.models import Assignment, User
from app.validation import clean_assignment, clean_username

main_bp = Blueprint("main", __name__)

DEFAULT_PER_PAGE = 10
MAX_PER_PAGE = 50
MAX_PAGE = 1_000_000

# The largest id a PostgreSQL integer column can hold. Bigger ids are a plain 404.
ASSIGNMENT_URL = "/assignments/<int(max=2147483647):assignment_id>"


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


def find_my_assignment(assignment_id):
    """Look up an assignment by id AND owner in a single query.

    Someone else's assignment gives None, exactly like one that does not exist.
    """
    return Assignment.query.filter_by(
        id=assignment_id, user_id=g.current_user_id
    ).first()


def assignment_not_found():
    return error_response("ASSIGNMENT_NOT_FOUND", "Assignment not found.", 404)


@main_bp.route("/assignments", methods=["POST"])
@token_required
def create_assignment():
    clean, message = clean_assignment(
        request.get_json(silent=True), title_required=True
    )
    if message:
        return error_response("INVALID_INPUT", message, 400)

    assignment = Assignment(user_id=g.current_user_id, **clean)
    db.session.add(assignment)
    db.session.commit()
    return jsonify(assignment.to_dict()), 201


@main_bp.route("/assignments", methods=["GET"])
@token_required
def list_assignments():
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", DEFAULT_PER_PAGE))
    except ValueError:
        return error_response(
            "INVALID_INPUT", "page and per_page must be integers.", 400
        )
    if not 1 <= page <= MAX_PAGE or not 1 <= per_page <= MAX_PER_PAGE:
        return error_response(
            "INVALID_INPUT",
            f"page must be 1 to {MAX_PAGE} and per_page 1 to {MAX_PER_PAGE}.",
            400,
        )

    # Filter by owner first, so the totals never count anyone else's records.
    query = Assignment.query.filter_by(user_id=g.current_user_id).order_by(
        Assignment.id
    )
    total = query.count()
    assignments = query.offset((page - 1) * per_page).limit(per_page).all()

    return jsonify(
        {
            "items": [assignment.to_dict() for assignment in assignments],
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                # Whole-number division that rounds up: 25 items at 10 a page is 3.
                "pages": (total + per_page - 1) // per_page,
            },
        }
    ), 200


@main_bp.route(ASSIGNMENT_URL, methods=["GET"])
@token_required
def get_assignment(assignment_id):
    assignment = find_my_assignment(assignment_id)
    if assignment is None:
        return assignment_not_found()
    return jsonify(assignment.to_dict()), 200


@main_bp.route(ASSIGNMENT_URL, methods=["PUT"])
@token_required
def update_assignment(assignment_id):
    assignment = find_my_assignment(assignment_id)
    if assignment is None:
        return assignment_not_found()

    clean, message = clean_assignment(
        request.get_json(silent=True), title_required=False
    )
    if message:
        return error_response("INVALID_INPUT", message, 400)

    for field, value in clean.items():
        setattr(assignment, field, value)
    db.session.commit()
    return jsonify(assignment.to_dict()), 200


@main_bp.route(ASSIGNMENT_URL, methods=["DELETE"])
@token_required
def delete_assignment(assignment_id):
    assignment = find_my_assignment(assignment_id)
    if assignment is None:
        return assignment_not_found()
    db.session.delete(assignment)
    db.session.commit()
    return "", 204
