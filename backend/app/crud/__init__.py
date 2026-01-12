"""
CRUD 操作模块
"""

from app.crud.base import CRUDBase
from app.crud.user import UserCRUD, get_user_crud

__all__ = [
    "CRUDBase",
    # User
    "UserCRUD",
    "get_user_crud",
]
