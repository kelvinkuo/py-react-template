"""
用户相关的 CRUD
"""

from sqlalchemy import and_

from app.core.security import get_password_hash
from app.crud.base import CRUDBase
from app.models.user import User


class UserCRUD(CRUDBase[User]):
    """用户仓储"""

    async def get_by_username(self, *, username: str) -> User | None:
        """根据用户名查询用户"""
        query = self.get_query().where(User.username == username)
        return await self._scalar(query)

    async def get_by_email(self, *, email: str) -> User | None:
        """根据邮箱查询用户"""
        query = self.get_query().where(User.email == email)
        return await self._scalar(query)

    async def create_with_password(self, *, obj_in) -> User:
        """创建用户并自动处理密码哈希"""
        data = obj_in.model_dump(exclude_unset=True) if hasattr(obj_in, 'model_dump') else obj_in
        if isinstance(data, dict) and "password" in data:
            password = data.pop("password")
            data["password_hash"] = get_password_hash(password)
        return await self.create(obj_in=data)


# 工厂函数便于使用
def get_user_crud(db) -> UserCRUD:
    """获取用户 CRUD 实例"""
    return UserCRUD(User, db=db)
