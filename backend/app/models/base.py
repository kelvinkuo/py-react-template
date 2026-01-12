"""
ORM 模型基础类
提供时间戳和软删除功能
"""

import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, func

from app.core.database import Base
from sqlalchemy.dialects.postgresql import UUID


class TimestampMixin:
    """时间戳 Mixin：提供 created_at 和 updated_at 字段"""

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        comment="创建时间",
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
        comment="更新时间",
    )


class SoftDeleteMixin:
    """软删除 Mixin：提供 deleted_at 字段"""

    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
        default=None,
        comment="删除时间，NULL 表示未删除",
    )

    @property
    def is_deleted(self) -> bool:
        """判断是否已删除"""
        return self.deleted_at is not None

    def soft_delete(self):
        """软删除：设置 deleted_at 为当前时间"""
        self.deleted_at = datetime.utcnow()

    def restore(self):
        """恢复：清除 deleted_at"""
        self.deleted_at = None


class BaseModel(Base, TimestampMixin, SoftDeleteMixin):
    """
    基础模型类
    包含 UUID 主键、时间戳和软删除功能
    """

    __abstract__ = True

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.uuid_generate_v4(),
        comment="主键 ID",
    )
