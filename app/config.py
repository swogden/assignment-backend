import os

from dotenv import load_dotenv

load_dotenv()  # must run before the classes below read the environment


def database_url():
    """Return DATABASE_URL, rewritten to name the driver we install (psycopg)."""
    url = os.getenv("DATABASE_URL", "sqlite:///dev.db")
    for prefix in ("postgres://", "postgresql://"):
        if url.startswith(prefix):
            return url.replace(prefix, "postgresql+psycopg://", 1)
    return url


class Config:
    SQLALCHEMY_DATABASE_URI = database_url()
    JWT_SECRET_KEY = os.getenv(
        "JWT_SECRET_KEY", "development-placeholder-not-for-production"
    )
    JWT_ALGORITHM = "HS256"
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # seconds

    @classmethod
    def validate(cls):
        """Development and testing have safe defaults, so nothing to check."""


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "testing-placeholder-that-is-32-bytes-long"


class ProductionConfig(Config):
    @classmethod
    def validate(cls):
        """Refuse to start in production with missing settings."""
        for name in ("DATABASE_URL", "JWT_SECRET_KEY"):
            if not os.getenv(name):
                raise RuntimeError(f"{name} must be set in production")


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}
