from pydantic import BaseModel, Field, ConfigDict
from typing import Annotated
from enum import Enum


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    id: int
    username: str
    role: str
    model_config = ConfigDict(from_attributes=True)


class ProjectResponse(BaseModel):
    id: int
    name: str
    owner_id: int
    model_config = ConfigDict(from_attributes=True)


class TaskResponse(BaseModel):
    id: int
    title: str
    project_id: int
    completed: bool
    doer_id: int | None
    model_config = ConfigDict(from_attributes=True)


class UserRequest(BaseModel):
    username: Annotated[str, Field(min_length=4, max_length=20)]
    password: Annotated[str, Field(min_length=8, max_length=40)]


class ChangePasswordRequest(BaseModel):
    current_password: Annotated[str, Field(min_length=8, max_length=40)]
    new_password: Annotated[str, Field(min_length=8, max_length=40)]


class AddProjectRequest(BaseModel):
    name: Annotated[str, Field(min_length=4, max_length=60)]


class AddTaskRequest(BaseModel):
    title: Annotated[str, Field(min_length=4, max_length=120)]
    project_id: int


class TaskFilter(str, Enum):
    complete = "complete"
    remain = "remain"
    free = "free"
    all = "all"


class ProjectFilter(str, Enum):
    MemberProject = "member"
    OwnerProject = "owner"
    all = "all"