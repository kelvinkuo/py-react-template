"""init

Revision ID: 5c73a4f19247
Revises:
Create Date: 2025-12-03 10:41:47.843804

初始化数据库结构 - 通用用户表
"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "5c73a4f19247"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """创建初始数据库结构"""

    # 启用 UUID 扩展
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')

    # 用户表 (Users)
    op.create_table(
        "users",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("uuid_generate_v4()"),
        ),
        sa.Column("username", sa.String(100), nullable=False, comment="用户名"),
        sa.Column("email", sa.String(255), nullable=True, comment="邮箱地址"),
        sa.Column("password_hash", sa.String(255), nullable=False, comment="密码哈希"),
        sa.Column("full_name", sa.String(100), nullable=False, comment="全名"),
        sa.Column("role", sa.String(50), nullable=True, comment="角色，如 admin, user 等"),
        sa.Column(
            "created_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.TIMESTAMP(timezone=True),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column("deleted_at", sa.TIMESTAMP(timezone=True), nullable=True, comment="软删除时间"),
    )

    # 索引：用户名唯一（未删除的记录）
    op.create_index(
        "idx_users_username_unique_active",
        "users",
        ["username"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    # 索引：邮箱唯一（未删除的记录，如果邮箱不为空）
    op.create_index(
        "idx_users_email_unique_active",
        "users",
        ["email"],
        unique=True,
        postgresql_where=sa.text("deleted_at IS NULL AND email IS NOT NULL"),
    )


def downgrade() -> None:
    """回滚数据库结构"""

    op.drop_index("idx_users_email_unique_active", table_name="users")
    op.drop_index("idx_users_username_unique_active", table_name="users")
    op.drop_table("users")
    op.execute('DROP EXTENSION IF EXISTS "uuid-ossp"')
