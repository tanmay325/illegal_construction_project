"""
Database connection and session management with PostGIS support
"""
from sqlalchemy import create_engine, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

# Create database engine
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,
    echo=settings.ENVIRONMENT == "development"
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for models
Base = declarative_base()


def init_postgis(connection, connection_record):
    """Initialize PostGIS extension on database connection"""
    cursor = connection.cursor()
    try:
        cursor.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
        connection.commit()
    except Exception as e:
        print(f"PostGIS extension initialization: {e}")
    finally:
        cursor.close()


# Register PostGIS initialization
event.listen(engine, "connect", init_postgis)


def get_db():
    """
    Dependency function to get database session
    Usage in FastAPI routes: db: Session = Depends(get_db)
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)
