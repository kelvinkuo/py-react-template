"""
统一登录接口
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.auth import LoginRequest, Token
from app.services.auth import AuthService

router = APIRouter()
service = AuthService()


@router.post("/login", response_model=Token, summary="统一登录")
async def login(req: LoginRequest, db: AsyncSession = Depends(get_db)):
    return await service.login(db, req)
