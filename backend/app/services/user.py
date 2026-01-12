"""
用户服务层
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import get_password_hash
from app.crud.user import get_user_crud
from app.models.user import User
from app.schemas.user import UserCreateRequest, UserListItem, UserProfile
from app.services.errors import BizValueError, PermissionError


class UserService:
    async def get_profile(self, current_user: User) -> UserProfile:
        """
        获取当前用户信息

        Args:
            current_user: 当前登录用户

        Returns:
            用户 Profile 信息
        """
        return UserProfile(
            id=str(current_user.id),
            name=current_user.full_name,
            avatar=None,
            email=current_user.email,
            role=current_user.role,
            roles=[current_user.role] if current_user.role else None,
        )

    async def create_user(
        self, db: AsyncSession, user_data: UserCreateRequest, current_user: User
    ) -> UserProfile:
        """
        创建用户

        Args:
            db: 数据库会话
            user_data: 用户创建数据
            current_user: 当前登录用户

        Returns:
            创建的用户信息

        Raises:
            PermissionError: 权限不足
            BizValueError: 业务逻辑错误
        """
        # 权限检查：仅 admin 可以创建用户
        if current_user.role not in ("admin", "super_admin"):
            raise PermissionError("仅管理员可创建用户")

        # 验证必填字段
        if not user_data.username:
            raise BizValueError("用户名不能为空")

        # 创建用户数据
        create_data = {
            "username": user_data.username,
            "email": user_data.email,
            "full_name": user_data.full_name,
            "role": user_data.role or "user",
            "password_hash": get_password_hash(user_data.password),
        }

        # 创建用户
        user_crud = get_user_crud(db)
        new_user = await user_crud.create(obj_in=create_data)

        return UserProfile(
            id=str(new_user.id),
            name=new_user.full_name,
            avatar=None,
            email=new_user.email,
            role=new_user.role,
            roles=[new_user.role] if new_user.role else None,
        )

    async def get_user_list(
        self, db: AsyncSession, current_user: User
    ) -> list[UserListItem]:
        """
        获取用户列表

        Args:
            db: 数据库会话
            current_user: 当前登录用户

        Returns:
            用户列表

        Raises:
            PermissionError: 权限不足
        """
        # 权限检查：仅 admin 可以查看用户列表
        if current_user.role not in ("admin", "super_admin"):
            raise PermissionError("仅管理员可查看用户列表")

        # 查询所有用户
        user_crud = get_user_crud(db)
        users = await user_crud.get_multi(skip=0, limit=1000)

        return [
            UserListItem(
                id=str(user.id),
                name=user.full_name,
                role=user.role or "user",
                phone_number=None,
                email=user.email,
                created_at=user.created_at.isoformat() if user.created_at else "",
            )
            for user in users
        ]
