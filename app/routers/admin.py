from fastapi import APIRouter, Query
from app.core.dependencies import *
from app.schemas import UserResponse, ProjectResponse
from app.services.admin import *

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/all/users", status_code=status.HTTP_200_OK,
            response_model=list[UserResponse])
async def get_all_users(admin: admin_dependency, db: db_dependency,
                        skip: int = Query(default=0, ge=0),
                        limit: int = Query(default=20, gt=0, le=100)):
    return await get_all_users_service(db, skip, limit)

@router.get("/all/projects", status_code=status.HTTP_200_OK,
            response_model=list[ProjectResponse])
async def get_all_projects(admin: admin_dependency, db: db_dependency,
                        skip: int = Query(default=0, ge=0),
                        limit: int = Query(default=20, gt=0, le=100)):
    return await get_all_projects_service(db, skip, limit)

@router.patch("/promote/{user_id}", status_code=status.HTTP_200_OK,
              response_model=UserResponse)
async def promote(admin: main_admin_dependency, db: db_dependency, user_id: int):
    return await promote_service(db, user_id)

@router.patch("/demote/{user_id}", status_code=status.HTTP_200_OK,
              response_model=UserResponse)
async def demote(admin: main_admin_dependency, db: db_dependency, user_id: int):
    return await demote_service(db, user_id)

@router.delete("/delete/user", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(admin: main_admin_dependency, db: db_dependency, user_id: int):
    return await delete_user_service(db, user_id)

@router.delete("/delete/project", status_code=status.HTTP_204_NO_CONTENT)
async def delete_project(admin: main_admin_dependency, db: db_dependency, project_id: int):
    return await delete_project_service(db, project_id)