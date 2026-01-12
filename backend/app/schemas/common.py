"""
通用响应 Schema
"""

import math
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field, computed_field

T = TypeVar("T")


class ErrorResponse(BaseModel):
    """错误响应：用于 4xx/5xx"""

    model_config = ConfigDict(from_attributes=True)

    detail: str = Field(..., description="错误原因")


class Page(BaseModel, Generic[T]):
    """分页响应"""

    model_config = ConfigDict(from_attributes=True)

    items: list[T] = Field(default_factory=list, description="数据列表")
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")

    @computed_field(return_type=int, description="总页数")
    def total_pages(self) -> int:
        if self.page_size <= 0:
            return 0
        return math.ceil(self.total / self.page_size)
