"""Application configuration.

Settings are read from environment variables (and an optional `.env` file)
using ``pydantic-settings``. This keeps configuration out of the source code
and makes the app behave well in any 12-factor deployment environment.
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly-typed application settings with sensible defaults."""

    # Display name surfaced in the OpenAPI / Swagger documentation.
    app_name: str = "Address Book API"

    # SQLAlchemy connection URL. Defaults to a SQLite file in the project root,
    # which satisfies the assignment's requirement of an SQLite database.
    database_url: str = "sqlite:///./address_book.db"

    # Root logging level for the application.
    log_level: str = "INFO"

    # Load values from a local `.env` file when present; unknown keys are ignored.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """Return a cached ``Settings`` instance.

    The ``lru_cache`` ensures the environment is parsed only once and the same
    object is reused everywhere (and is easy to override in tests).
    """

    return Settings()
