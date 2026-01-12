"""
创建示例用户脚本（幂等）
- 创建一个简单的测试用户
- 用户名: user  密码: user123
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import text  # noqa: E402

from app.core.database import AsyncSessionLocal  # noqa: E402
from app.core.security import get_password_hash  # noqa: E402

USER_USERNAME = "user"
USER_PASSWORD = "user123"
USER_FULL_NAME = "测试用户"
USER_EMAIL = "user@example.com"
USER_ROLE = "user"


async def create_user():
    """创建示例用户（幂等）"""
    async with AsyncSessionLocal() as session:
        try:
            # 检查用户是否已存在
            existing_user = await session.execute(
                text(
                    """
                    SELECT id, username, full_name FROM users
                    WHERE username = :username
                      AND deleted_at IS NULL
                    LIMIT 1
                    """
                ),
                {"username": USER_USERNAME},
            )
            user_row = existing_user.first()
            
            if user_row:
                print(f"⚠️ 用户已存在: {user_row[1]} (ID: {user_row[0]})")
                print(f"  用户名: {USER_USERNAME}")
                print(f"  密码: {USER_PASSWORD}")
                await session.commit()
                return

            # 创建用户
            pwd_hash = get_password_hash(USER_PASSWORD)
            user_result = await session.execute(
                text(
                    """
                    INSERT INTO users (
                        username, email, full_name, password_hash, role
                    ) VALUES (
                        :username, :email, :full_name, :password_hash, :role
                    )
                    RETURNING id, username, full_name, email, role
                    """
                ),
                {
                    "username": USER_USERNAME,
                    "email": USER_EMAIL,
                    "full_name": USER_FULL_NAME,
                    "password_hash": pwd_hash,
                    "role": USER_ROLE,
                },
            )
            user = user_result.first()
            await session.commit()

            print("✅ 成功创建示例用户")
            print(f"  用户名: {USER_USERNAME}")
            print(f"  密码: {USER_PASSWORD}")
            print(f"  姓名: {user[2]}")
            print(f"  邮箱: {user[3]}")
            print(f"  角色: {user[4]}")
            print(f"  用户ID: {user[0]}")

        except Exception as e:
            await session.rollback()
            print(f"❌ 创建失败: {e}")
            import traceback

            traceback.print_exc()
            raise


if __name__ == "__main__":
    print("开始创建示例用户...\n")
    asyncio.run(create_user())
    print("\n✅ 完成！")
