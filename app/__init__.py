"""Address Book API — a minimal FastAPI application.

The package is organised in layers so that responsibilities stay isolated:

    core/     application configuration and logging
    db/       database engine and session management
    models/   SQLModel ORM tables
    schemas/  Pydantic request/response models (validation boundary)
    crud/     reusable database operations
    api/      HTTP routers
    utils/    framework-agnostic helpers (e.g. distance maths)
"""

__version__ = "1.0.0"
