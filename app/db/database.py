from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql+asyncpg://postgres:1234@localhost:5432/mvpnu"

# Engine assíncrono
engine = create_async_engine(
    DATABASE_URL,
    echo=True  # mostra SQL no terminal (opcional)
)

# Session assíncrona
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()

# Dependência para FastAPI
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session