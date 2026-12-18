from fastapi import Depends, HTTPException, status
from app.core.security import oauth2_schema, password_hash
from app.database.database import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import setting
from typing import Annotated
from app.database.models import User
import jwt


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def get_current_access(token: Annotated[str, Depends(oauth2_schema)],
                             db: Annotated[AsyncSession, Depends(get_db)]):
    try:
        payload = jwt.decode(token, setting.SECRET_KEY, algorithms=["HS256"])
        user_id = int(payload["sub"])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="token has expired")
    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(status_code=401, detail="invalid token")

    user = await db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=401, detail="token no longer exist")
    return {"id": user_id, "role": user.role}


user_dependency = Annotated[dict, Depends(get_current_access)]
db_dependency = Annotated[AsyncSession, Depends(get_db)]


async def get_admin(user: user_dependency):
    if user.get("role") != "admin":
        raise HTTPException(status_code=403)
    return user.get("id")

admin_dependency = Annotated[int, Depends(get_admin)]

async def get_main_admin(admin: admin_dependency, db: db_dependency) -> int:
    userdb = await db.get(User, int(admin))
    if (userdb.username != setting.ADMIN_USERNAME or
            not password_hash.verify(setting.ADMIN_PASSWORD, userdb.hashed_password)):
        raise HTTPException(status_code=403)
    return admin

main_admin_dependency = Annotated[int, Depends(get_main_admin)]