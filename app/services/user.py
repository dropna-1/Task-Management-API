from sqlalchemy.ext.asyncio import AsyncSession
from app.database.models import User, Project, Task, project_members
from app.schemas import ChangePasswordRequest
from app.core.security import password_hash
from app.core.exceptions import *
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy import select, exists
from app.schemas import ProjectFilter


async def change_password_service(db: AsyncSession, user_id: int, form: ChangePasswordRequest):
    user = await db.get(User, user_id)
    if user is None:
        raise UserNotFoundError()
    if not password_hash.verify(form.current_password, user.hashed_password):
        raise PasswordWrongError()
    user.hashed_password = password_hash.hash(form.new_password)
    await db.commit()


async def get_my_project_service(user_id: int, db: AsyncSession, project_filter: ProjectFilter):
    stmt = select(User).options(selectinload(User.member_projects),
                                selectinload(User.owner_projects)).where(User.id == user_id)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()
    if user is None:
        raise UserNotFoundError()

    if project_filter == ProjectFilter.OwnerProject:
        return user.owner_projects
    elif project_filter == ProjectFilter.MemberProject:
        return user.member_projects

    projects = {project.id : project for project in user.member_projects + user.owner_projects}
    return list(projects.values())


async def accept_task_service(task_id: int, user_id: int, db: AsyncSession):
    stmt = select(Task).options(joinedload(Task.project)).where(Task.id == task_id)
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if task is None:
        raise TaskNotFoundError()
    if task.completed:
        raise TaskCompletedError()
    if task.doer_id is not None:
        raise TaskAlreadySelectedError()

    stmt = select(exists().where(project_members.c.project_id == task.project_id,
                                 project_members.c.user_id == user_id))
    is_member = await db.scalar(stmt)
    if task.project.owner_id != user_id and not is_member:
        raise ForbiddenError()

    user = await db.get(User, user_id)
    task.doer = user
    await db.commit()
    return task


async def reject_task_service(task_id: int, user_id: int, db: AsyncSession):
    stmt = select(Task).options(selectinload(Task.project)).where(Task.id == task_id)
    result = await db.execute(stmt)
    task = result.scalar_one_or_none()

    if task is None:
        raise TaskNotFoundError()
    if task.completed:
        raise TaskCompletedError()
    if task.doer_id != user_id and user_id != task.project.owner_id:
        raise ForbiddenError()
    task.doer_id = None
    await db.commit()


async def leave_service(project_id: int, user_id: int, db: AsyncSession):
    stmt = select(Project).options(selectinload(Project.members),
                                   selectinload(Project.project_tasks)).where(Project.id == project_id)
    result = await db.execute(stmt)
    project = result.scalar_one_or_none()

    if project is None:
        raise ProjectNotFoundError()
    if user_id == project.owner_id:
        raise ForbiddenError()
    if user_id in [task.doer_id for task in project.project_tasks if not task.compeleted]:
        raise MemberHasTaskError()
    user = await db.get(User, user_id)
    if user not in project.members:
        raise MemberNotExistError()

    project.members.remove(user)
    await db.commit()