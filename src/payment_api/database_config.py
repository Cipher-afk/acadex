from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os
from config import settings
from sqlmodel import SQLModel
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator


engine = create_async_engine(
    url=settings.DATABASE_URL, echo=os.getenv("SQL_ECHO", "0") == "1", pool_pre_ping=True
)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_session() -> AsyncGenerator[AsyncSession,None]:
    async with async_session() as session:
        yield session

get_session_ctx = asynccontextmanager(get_session)