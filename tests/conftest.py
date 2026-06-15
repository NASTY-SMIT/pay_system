import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.database import get_db
import app.main as app_main
from app.models.base import Base
import app.models  # noqa: F401 — регистрирует все модели в Base.metadata

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


@pytest_asyncio.fixture(scope="function", autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db_session():
    async with TestingSessionLocal() as session:
        yield session


@pytest_asyncio.fixture
async def client(db_session: AsyncSession):
    async def override_get_db():
        yield db_session

    app_main.app.dependency_overrides[get_db] = override_get_db
    transport = ASGITransport(app=app_main.app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    app_main.app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def test_user(db_session: AsyncSession):
    from app.repositories.user import UserRepository
    from app.repositories.account import AccountRepository
    from app.services.auth import hash_password

    repo = UserRepository(db_session)
    user = await repo.create(
        email="testuser@example.com",
        password_hash=hash_password("testpassword"),
        full_name="Test User",
    )
    acc_repo = AccountRepository(db_session)
    await acc_repo.create(user_id=user.id)
    await db_session.commit()
    return user


@pytest_asyncio.fixture
async def test_admin(db_session: AsyncSession):
    from app.models.admin import Admin
    from app.services.auth import hash_password

    admin = Admin(
        email="testadmin@example.com",
        password_hash=hash_password("adminpassword"),
        full_name="Test Admin",
    )
    db_session.add(admin)
    await db_session.commit()
    await db_session.refresh(admin)
    return admin


@pytest_asyncio.fixture
async def user_token(client: AsyncClient, test_user):
    resp = await client.post(
        "/auth/login",
        json={"email": test_user.email, "password": "testpassword"},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]


@pytest_asyncio.fixture
async def admin_token(client: AsyncClient, test_admin):
    resp = await client.post(
        "/auth/admin/login",
        json={"email": test_admin.email, "password": "adminpassword"},
    )
    assert resp.status_code == 200
    return resp.json()["access_token"]
