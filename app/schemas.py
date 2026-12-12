from pydantic import BaseModel, Field
from typing import Annotated
from enum import Enum


class LoginResponse(BaseModel):
    access_token: str
    token_type: str


class UserResponse(BaseModel):
    id: int
    username: str
    role: str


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
    MemberProject = "MemberProject"
    OwnerProject = "OwnerProject"
    all = "all"