"""
用户相关接口
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserCreateRequest, UserListItem, UserProfile
from app.services.user import UserService

router = APIRouter()
service = UserService()


@router.get("/profile", response_model=UserProfile, summary="获取当前用户信息")
async def get_user_profile(
    current_user: User = Depends(get_current_user),
) -> UserProfile:
    """
    获取当前登录用户的基本信息

    Returns:
        用户基本信息
    """
    return await service.get_profile(current_user)


@router.get("/list", response_model=list[UserListItem], summary="获取用户列表")
async def get_user_list(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> list[UserListItem]:
    """
    获取用户列表（仅 admin 可访问）

    Args:
        current_user: 当前登录用户
        db: 数据库会话

    Returns:
        用户列表
    """
    return await service.get_user_list(db, current_user)


@router.post("/create", response_model=UserProfile, summary="创建用户")
async def create_user(
    user_data: UserCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserProfile:
    """
    创建用户（仅 admin 可访问）

    Args:
        user_data: 用户创建数据
        current_user: 当前登录用户
        db: 数据库会话

    Returns:
        创建的用户信息
    """
    return await service.create_user(db, user_data, current_user)
