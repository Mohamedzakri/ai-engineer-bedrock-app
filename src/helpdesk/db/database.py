from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from helpdesk.config import get_settings

settings = get_settings()

# 1. The engine: one per app. It manages a pool of connections to Postgres.
engine = create_engine(
    str(settings.database_url), echo=settings.db_echo
)  # echo=True prints the SQL it runs (handy while learning)

# 2. A session factory. Each request gets its own short-lived Session from this.
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


# 3. A FastAPI dependency: opens a session per request and always closes it.
def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
