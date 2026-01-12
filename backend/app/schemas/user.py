"""
用户相关的 Schema
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class UserBase(BaseModel):
    """用户基础 Schema"""

    username: str = Field(..., description="用户名")
    email: str | None = Field(None, description="邮箱地址")
    full_name: str = Field(..., description="姓名")
    role: str | None = Field(None, description="角色，如 admin, user 等")


class UserCreate(UserBase):
    """创建用户的 Schema"""

    password: str = Field(..., min_length=6, description="密码")


class UserUpdate(BaseModel):
    """更新用户的 Schema"""

    username: str | None = Field(None, description="用户名")
    email: str | None = Field(None, description="邮箱地址")
    full_name: str | None = Field(None, description="姓名")
    password: str | None = Field(None, min_length=6, description="密码")
    role: str | None = Field(None, description="角色")


class UserInDB(UserBase):
    """数据库中的用户 Schema（包含敏感信息）"""

    id: UUID
    password_hash: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None

    class Config:
        from_attributes = True


class User(UserBase):
    """用户响应 Schema（不包含敏感信息）"""

    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserCreateRequest(BaseModel):
    """创建用户的通用 Schema（用于 API）"""

    username: str = Field(..., description="用户名")
    email: str | None = Field(None, description="邮箱地址")
    full_name: str = Field(..., description="姓名")
    role: str | None = Field(None, description="角色，如 admin, user 等")
    password: str = Field(..., min_length=6, description="密码")


class UserProfile(BaseModel):
    """用户 Profile Schema（用于前端）"""

    id: str = Field(..., description="用户 ID")
    name: str = Field(..., description="姓名")
    avatar: str | None = Field(None, description="头像 URL")
    email: str | None = Field(None, description="邮箱")
    role: str | None = Field(None, description="角色")
    roles: list[str] | None = Field(None, description="角色列表")

    class Config:
        from_attributes = True


class UserListItem(BaseModel):
    """用户列表项 Schema（用于前端）"""

    id: str = Field(..., description="用户 ID")
    name: str = Field(..., description="姓名")
    role: str = Field(..., description="角色")
    phone_number: str | None = Field(None, description="手机号")
    email: str | None = Field(None, description="邮箱")
    created_at: str = Field(..., description="创建时间")

    class Config:
        from_attributes = True
