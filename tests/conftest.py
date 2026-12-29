import pytest_asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from app.core.config import setting
from app.database.database import Base
from httpx import AsyncClient, ASGITransport
from main import app
from app.core.dependencies import get_db

@pytest_asyncio.fixture
async def engine():

    if not setting.TEST_DATABASE_URL:
        raise RuntimeError("TEST_DATABASE_URL is not configured")

    engine = create_async_engine(setting.TEST_DATABASE_URL)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest_asyncio.fixture
async def db_session(engine):
    async with engine.connect() as conn:

        transaction = await conn.begin()
        test_session_local = async_sessionmaker(bind=conn, expire_on_commit=False,
                                              join_transaction_mode="create_savepoint")

        async with test_session_local() as session:
            yield session

        await transaction.rollback()


@pytest_asyncio.fixture
async def client(db_session):

    original_dependencies = app.dependency_overrides.copy()

    async def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db

    try:
        async with AsyncClient(transport=ASGITransport(app=app),
                base_url="http://test") as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        app.dependency_overrides.update(original_dependencies)
