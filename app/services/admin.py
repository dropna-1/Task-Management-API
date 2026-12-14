from sqlalchemy.ext.asyncio import AsyncSession
from app.core.exceptions import *
from app.database.models import User, Project
from sqlalchemy import select


async def get_all_users_service(db: AsyncSession, skip: int, limit: int):
    result = await db.execute(select(User).offset(skip).limit(limit))
    users = result.scalars().all()
    return users


async def get_all_projects_service(db: AsyncSession, skip: int, limit: int):
    result = await db.execute(select(Project).offset(skip).limit(limit))
    projects = result.scalars().all()
    return projects


async def promote_service(db: AsyncSession, user_id: int):
    user = await db.get(User, user_id)
    if user is None:
        raise UserNotFoundError()
    if user.role == "admin":
        raise PromotedError()
    user.role = "admin"
    await db.commit()
    return user


async def demote_service(db: AsyncSession, user_id: int):
    user = await db.get(User, user_id)
    if user is None:
        raise UserNotFoundError()
    if user.role == "user":
        raise DemotedError()
    user.role = "user"
    await db.commit()
    return user


async def delete_user_service(db: AsyncSession, user_id: int):
    user = await db.get(User, user_id)
    if user is None:
        raise UserNotFoundError()
    stmt = select(Project).where(Project.owner_id == user_id)
    result = await db.scalars(stmt)
    if result.first() is not None:
        raise UserOwnsProjectError()
    await db.delete(user)
    await db.commit()


async def delete_project_service(db: AsyncSession, project_id: int):
    project = await db.get(Project, project_id)
    if project is None:
        raise ProjectNotFoundError()
    await db.delete(project)
    await db.commit()