import click
from flask.cli import with_appcontext
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import User
from app.validation import check_password, clean_username


@click.command("create-admin")
@click.option("--username", prompt="Admin username")
@click.option(
    "--password", prompt="Admin password", hide_input=True, confirmation_prompt=True
)
@with_appcontext
def create_admin(username, password):
    """Create an administrator. There is deliberately no public route for this."""
    username, name_error = clean_username(username)
    password, password_error = check_password(password)
    if name_error or password_error:
        raise click.ClickException(name_error or password_error)

    db.session.add(
        User(
            username=username,
            password_hash=generate_password_hash(password),
            role="admin",
        )
    )
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise click.ClickException("That username is already registered.")
    click.echo(f"Administrator '{username}' created.")
