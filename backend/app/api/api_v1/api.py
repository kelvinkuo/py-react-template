"""
API V1 路由汇聚
将所有端点路由汇聚到一起
"""

from fastapi import APIRouter

from app.api.api_v1.endpoints import auth, user

api_router = APIRouter()

# 注册各个端点路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(user.router, prefix="/user", tags=["用户"])
