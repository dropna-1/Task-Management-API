from sqlalchemy import text, select
from app.database.models import User
from app.core.security import password_hash

async def test_database_connection(db_session):
    result = await db_session.execute(text("SELECT 1"))
    assert result.scalar_one() == 1


async def test_client_connection(client):
    result = await client.get("/")
    assert result.status_code != 500


async def test_signup(client, db_session):
    user_test = {
        "username": "test_user",
        "password": "test_password"
    }
    result = await client.post("/auth/signup", json=user_test)

    stmt = select(User).where(User.username == "test_user")
    db_result = await db_session.execute(stmt)

    assert result.status_code == 201
    assert db_result.scalar_one_or_none() is not None

    result = await client.post("/auth/signup", json=user_test)
    assert result.status_code == 409


async def test_signup_incorrect_input(client, db_session):
    result = await client.post("/auth/signup", json={
        "username": "ted",
        "password": "test"
    })
    stmt = select(User).where(User.username == "ted")
    db_result = await db_session.execute(stmt)

    assert result.status_code == 422
    assert db_result.scalar_one_or_none() is None


async def test_login(client, db_session):
    user_test = {
        "username": "test_user",
        "password": "test_password"
    }
    result = await client.post("/auth/login", data=user_test)
    assert result.status_code == 401

    user = User(username=user_test["username"],
                hashed_password=password_hash.hash(user_test["password"]))
    db_session.add(user)
    await db_session.commit()

    result = await client.post("/auth/login", data=user_test)
    assert result.status_code == 200
    assert "access_token" in result.json()