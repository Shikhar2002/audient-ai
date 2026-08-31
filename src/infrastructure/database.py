from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base
from .config import config

Base = declarative_base()

engine = create_engine(
    config.storage.database_url,
    echo=False,
    connect_args={'check_same_thread': False} if 'sqlite' in config.storage.database_url else {}
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db():
    from src.adapters.persistence import models  # noqa: import to register models
    Base.metadata.create_all(bind=engine)

def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
