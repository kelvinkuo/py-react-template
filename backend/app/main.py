"""
FastAPI 应用入口
程序启动文件
"""

import logging
import traceback

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.api_v1.api import api_router
from app.core.config import settings
from app.core.logging import init_logger
from app.services.errors import AppBaseError

# 初始化日志
init_logger()
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.app.name,
    description=settings.app.description,
    version=settings.app.version,
    debug=settings.app.debug,
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors.allow_origins,
    allow_credentials=settings.cors.allow_credentials,
    allow_methods=settings.cors.allow_methods,
    allow_headers=settings.cors.allow_headers,
)


# 注册异常处理器
@app.exception_handler(AppBaseError)
async def app_exception_handler(request: Request, exc: AppBaseError):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.msg,
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # 1. 无论什么环境，后端日志必须记录详细堆栈，方便运维查错
    logger.error(f"Global exception: {exc}", exc_info=True)

    # 2. 准备基础响应内容
    status_code = 500
    content = {
        "detail": "系统内部错误，请联系管理员"  # 默认的高冷文案
    }

    # 3. 【关键点】如果是调试模式，注入详细信息
    if settings.app.debug:
        # 覆盖 detail，显示真实的错误信息 (如 "KeyError: 'id'")
        content["detail"] = f"Internal Error: {str(exc)}"

        # 增加一个 debug 字段，放入完整的堆栈信息
        # 前端开发者F12看到这个会感动得哭出来
        content["debug_traceback"] = traceback.format_exc()

    return JSONResponse(status_code=status_code, content=content)


# 注册 API 路由
app.include_router(api_router, prefix="/api/v1")


@app.get("/", tags=["根路径"])
async def root():
    """根路径"""
    return {
        "message": "Welcome to Startup Lab API",
        "version": settings.app.version,
        "docs": "/docs",
    }


@app.get("/health", tags=["健康检查"])
async def health_check():
    """健康检查"""
    return {"status": "ok"}
