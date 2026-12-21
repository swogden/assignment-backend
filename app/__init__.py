from flask import Flask

from app.cli import create_admin
from app.config import config_by_name
from app.errors import register_error_handlers
from app.extensions import db, migrate


def create_app(config_name="development"):
    """Application factory: build and return one configured app."""
    app = Flask(__name__)

    config_class = config_by_name[config_name]
    config_class.validate()
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    # Imported here, not at the top, to avoid circular imports.
    from app.auth import auth_bp
    from app.main import main_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.cli.add_command(create_admin)

    register_error_handlers(app)

    return app
