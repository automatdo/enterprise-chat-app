from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from app.core.config import settings
import asyncio

# SQLite URL for async
ASYNC_DATABASE_URL = settings.database_url.replace("sqlite://", "sqlite+aiosqlite://")

# Create async engine
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=settings.debug,
    future=True
)

# Create async session factory
AsyncSessionLocal = sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Create base class for models
Base = declarative_base()


async def get_db_session():
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Initialize database tables"""
    async with async_engine.begin() as conn:
        # Import models to register them
        from app.models.conversation import Conversation
        from app.models.message import Message
        from app.models.file_metadata import FileMetadata
        from app.models.user_preferences import UserPreferences
        
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)
        print("✅ Database initialized successfully!")