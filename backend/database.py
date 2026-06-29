"""
database.py — SQLAlchemy engine, session, and base setup.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from backend.config import MYSQL_URL


# Create the engine (connection pool)
engine = create_engine(
    MYSQL_URL,
    pool_pre_ping=True,          # Auto-reconnect on stale connections
    pool_recycle=3600,           # Recycle connections every hour
    echo=False,                  # Set True to log all SQL (useful for debugging)
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


# Base class for ORM models
class Base(DeclarativeBase):
    pass


# ─── FastAPI dependency ────────────────────────────────────────────────────────
def get_db():
    """
    Yields a database session for use in FastAPI route handlers.
    Automatically closes the session when the request is done.

    Usage in a route:
        @router.get("/example")
        def my_route(db: Session = Depends(get_db)):
            ...
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
