from flask import jsonify
from werkzeug.exceptions import HTTPException


def error_response(code, message, status):
    """Build the one error shape used by the whole API."""
    return jsonify({"code": code, "message": message}), status


def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        """Turn Flask's own HTML errors (404, 405, 500...) into our JSON shape."""
        code = error.name.upper().replace(" ", "_")
        return error_response(code, error.description, error.code)
