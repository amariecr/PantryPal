
import os

from dotenv import load_dotenv

load_dotenv()


class Config:

    PRODUCTION = (
        os.getenv("APP_ENV") == "production"
    )

    SECRET_KEY = os.getenv("SECRET_KEY")

    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///pantrypal.db"
    )

    if SQLALCHEMY_DATABASE_URI.startswith(
        "postgres://"
    ):

        SQLALCHEMY_DATABASE_URI = (
            SQLALCHEMY_DATABASE_URI.replace(
                "postgres://",
                "postgresql://",
                1
            )
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True
    }

    # Session security
    SESSION_COOKIE_HTTPONLY = True

    SESSION_COOKIE_SAMESITE = "Lax"

    SESSION_COOKIE_SECURE = PRODUCTION

    # Remember-me cookie security
    REMEMBER_COOKIE_HTTPONLY = True

    REMEMBER_COOKIE_SECURE = PRODUCTION

    REMEMBER_COOKIE_SAMESITE = "Lax"

    # Limit submitted request size
    MAX_CONTENT_LENGTH = 1024 * 1024

    if PRODUCTION:

        if not SECRET_KEY:
            raise RuntimeError(
                "SECRET_KEY must be configured."
            )

        if not SQLALCHEMY_DATABASE_URI.startswith(
            "postgresql://"
        ):
            raise RuntimeError(
                "A PostgreSQL database is required "
                "in production."
            )
