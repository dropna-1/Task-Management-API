from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models import Project
from app.core.exceptions import *
from app.database.models import Task, User
from sqlalchemy import select, and_
from sqlalchemy.orm import selectinload
from app.schemas import TaskFilter


async def add_task_service(title: str, project_id: int, user_id: int, db: AsyncSession):
    stmt = select(Project).options(selectinload(Project.project_tasks)).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if project is None:
        raise ProjectNotFoundError()
    if project.owner_id != user_id:
        raise ForbiddenError()

    stmt = select(Task).where(and_(Task.project_id == project_id, Task.title == title))
    result = await db.execute(stmt)
    if result.scalar_one_or_none() is not None:
        raise TaskAlreadySelectedError()

    task = Task(title=title, project_id=project_id)

    task.project = project
    db.add(task)
    await db.commit()
    return task


async def complete_task_service(task_id: int, user_id: int, db: AsyncSession):
    task = await db.get(Task, task_id)
    if task is None:
        raise TaskNotFoundError()
    if task.completed:
        raise TaskCompletedError()
    if task.doer_id != user_id:
        raise ForbiddenError()
    task.completed = True
    await db.commit()


async def delete_task_service(task_id: int, user_id: int, db: AsyncSession):
    stmt = select(Task).options(selectinload(Task.project)).where(Task.id == task_id)
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()
    if task is None:
        raise TaskNotFoundError()
    if task.project.owner_id != user_id:
        raise ForbiddenError()
    await db.delete(task)
    await db.commit()


async def get_tasks_service(db: AsyncSession, user_id: int,
                                      project_id: int, task_filter: TaskFilter):
    user = await db.get(User, user_id)
    if user is None:
        raise UserNotFoundError()

    stmt = (select(Project).options(selectinload(Project.members)).where(Project.id == project_id))
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if project is None:
        raise ProjectNotFoundError()
    if user_id != project.owner_id and user not in project.members:
        raise ForbiddenError()

    stmt = select(Task).where(Task.project_id == project_id)
    if task_filter == TaskFilter.remain:
        stmt = stmt.where(Task.completed.is_(False))
    elif task_filter == TaskFilter.complete:
        stmt = stmt.where(Task.completed.is_(True))
    elif task_filter == TaskFilter.free:
        stmt = stmt.where(Task.doer_id.is_(None))

    result = await db.scalars(stmt)
    return result.all()