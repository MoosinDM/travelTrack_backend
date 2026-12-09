from sqlalchemy import create_engine, TypeDecorator, CHAR
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER
from .config import settings
import uuid


class UUID(TypeDecorator):
    """Platform-independent UUID type.

    Uses UUID columns in SQL Server, and CHAR(32) in others.
    """
    impl = UNIQUEIDENTIFIER
    cache_ok = True

    def load_dialect_impl(self, dialect):
        if dialect.name == 'mssql':
            return dialect.type_descriptor(UNIQUEIDENTIFIER())
        else:
            return dialect.type_descriptor(CHAR(32))

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        elif dialect.name == 'mssql':
            # For SQL Server, keep as UUID object to ensure proper handling
            # But also ensure it's a proper UUID object
            if not isinstance(value, uuid.UUID):
                try:
                    value = uuid.UUID(str(value))
                except (ValueError, AttributeError):
                    return None
            return value
        else:
            return str(value).replace('-', '')

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        elif dialect.name == 'mssql':
            return value
        else:
            return uuid.UUID(value)


# Use SQL Server for development/production
DATABASE_URL = settings.DATABASE_URL
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_size=20,  # Increased from 5 to 20 for better WebSocket support
    max_overflow=20,  # Increased from 10 to 20 for additional connections
    # SQL Server specific settings
    fast_executemany=False,
    # Disable prepared statement caching to avoid handle errors
    use_setinputsizes=False,
    # Additional SQL Server settings to handle UUID properly
    isolation_level="READ COMMITTED",
    # Disable statement caching to avoid prepared statement errors
    pool_recycle=1800,
    # Disable prepared statements completely
    connect_args={
        "autocommit": True,
        "ansi": True,
        "unicode_results": True,
        "timeout": 30
    },
    pool_timeout=60  # Increased from 30 to 60 seconds
)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create Base class for models
Base = declarative_base()


def get_db():
    """
    Dependency function that yields a database session.
    Used in FastAPI dependency injection.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
