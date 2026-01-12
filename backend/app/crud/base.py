"""
通用 CRUD 基类
提供基础的增删改查功能
"""

from datetime import datetime
from typing import Any, Generic, TypeVar
from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.base import BaseModel as ORMBaseModel

ModelType = TypeVar("ModelType", bound=ORMBaseModel)


class CRUDBase(Generic[ModelType]):
    """
    通用 CRUD 基类
    - 统一处理软删除
    - 提供基础的增删改查功能
    """

    def __init__(self, model: type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db

    # --------------------
    # 内部辅助
    # --------------------
    def _base_filters(self) -> list[Any]:
        """基础过滤条件（软删除）"""
        return [self.model.deleted_at.is_(None)]

    def get_query(self):
        """起始查询（已包含软删除过滤）"""
        return select(self.model).where(*self._base_filters())

    async def _scalar(self, query):
        """执行查询并返回单个结果"""
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    # --------------------
    # 基础 CRUD
    # --------------------
    async def get(self, id: UUID) -> ModelType | None:
        """根据 ID 获取单个记录"""
        query = self.get_query().where(self.model.id == id)
        return await self._scalar(query)

    async def get_multi(
        self,
        *,
        skip: int = 0,
        limit: int = 100,
        filters: list[Any] | None = None,
    ) -> list[ModelType]:
        """获取多个记录"""
        query = self.get_query()
        if filters:
            for condition in filters:
                query = query.where(condition)
        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def create(self, *, obj_in: BaseModel | dict[str, Any]) -> ModelType:
        """创建新记录"""
        data = (
            obj_in.model_dump(exclude_unset=True)
            if isinstance(obj_in, BaseModel)
            else dict(obj_in)
        )

        db_obj = self.model(**data)
        self.db.add(db_obj)
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj

    async def update(
        self, *, db_obj: ModelType, obj_in: BaseModel | dict[str, Any]
    ) -> ModelType:
        """更新记录"""
        data = (
            obj_in.model_dump(exclude_unset=True)
            if isinstance(obj_in, BaseModel)
            else dict(obj_in)
        )

        for field, value in data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db_obj.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(db_obj)
        return db_obj

    async def delete(self, *, id: UUID) -> ModelType | None:
        """软删除记录"""
        db_obj = await self.get(id)
        if db_obj:
            db_obj.soft_delete()
            await self.db.commit()
            await self.db.refresh(db_obj)
        return db_obj

    async def restore(self, *, id: UUID) -> ModelType | None:
        """恢复已删除的记录"""
        query = select(self.model).where(self.model.id == id)
        db_obj = await self._scalar(query)
        if db_obj and db_obj.is_deleted:
            db_obj.restore()
            await self.db.commit()
            await self.db.refresh(db_obj)
        return db_obj

    async def count(self, *, filters: list[Any] | None = None) -> int:
        """统计记录数量"""
        from sqlalchemy import func

        query = (
            select(func.count()).select_from(self.model).where(*self._base_filters())
        )
        if filters:
            for condition in filters:
                query = query.where(condition)

        result = await self.db.execute(query)
        return result.scalar() or 0
