"""
用户模型
"""

from sqlalchemy import Column, Index, String, text

from app.models.base import BaseModel


class User(BaseModel):
    """用户表"""

    __tablename__ = "users"

    # 登录标识
    username = Column(String(100), nullable=False, comment="用户名，用于登录")
    email = Column(String(255), nullable=True, comment="邮箱地址")

    # 认证信息
    password_hash = Column(String(255), nullable=False, comment="密码哈希")

    # 基础信息
    full_name = Column(String(100), nullable=False, comment="全名")
    role = Column(String(50), nullable=True, comment="角色，如 admin, user 等")

    __table_args__ = (
        # 用户名唯一索引（未删除的记录）
        Index(
            "idx_users_username_unique_active",
            "username",
            unique=True,
            postgresql_where=text("deleted_at IS NULL"),
        ),
        # 邮箱唯一索引（未删除的记录，如果邮箱不为空）
        Index(
            "idx_users_email_unique_active",
            "email",
            unique=True,
            postgresql_where=text("deleted_at IS NULL AND email IS NOT NULL"),
        ),
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username={self.username}, role={self.role})>"
