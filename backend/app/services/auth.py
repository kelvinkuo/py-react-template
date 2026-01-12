"""
认证服务：统一登录入口
"""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import create_access_token, verify_password
from app.crud.user import get_user_crud
from app.schemas.auth import LoginRequest, Token
from app.services.errors import AuthError


class AuthService:
    async def login(self, db: AsyncSession, req: LoginRequest) -> Token:
        """
        用户登录

        Args:
            db: 数据库会话
            req: 登录请求

        Returns:
            Token 响应

        Raises:
            AuthError: 认证失败
        """
        user_crud = get_user_crud(db)

        # 根据用户名查询用户
        user = await user_crud.get_by_username(username=req.username)

        if not user:
            raise AuthError("用户名或密码错误")

        # 校验密码
        if not verify_password(req.password, user.password_hash):
            raise AuthError("用户名或密码错误")

        # 生成 token
        token = create_access_token(
            data={
                "sub": str(user.id),
                "user_id": str(user.id),
                "role": user.role or "user",
            }
        )
        return Token(access_token=token, token_type="bearer")
