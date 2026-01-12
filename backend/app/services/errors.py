"""
自定义异常
"""


class AppBaseError(Exception):
    """项目所有自定义异常的基类"""

    def __init__(self, msg: str, status_code: int = 400, code: int = None):
        self.msg = msg
        self.status_code = status_code
        self.code = code or status_code


class AuthError(AppBaseError):
    def __init__(self, msg: str = "认证失败"):
        super().__init__(msg, status_code=401)


class PermissionError(AppBaseError):
    def __init__(self, msg: str = "权限不足"):
        super().__init__(msg, status_code=403)


class NotFoundError(AppBaseError):
    def __init__(self, msg: str = "资源不存在"):
        super().__init__(msg, status_code=404)


class BizValueError(AppBaseError):
    """
    最常用的异常。
    当参数校验通过(Schema没报错)，但业务逻辑校验不通过时使用。
    """

    def __init__(self, msg: str):
        super().__init__(msg, status_code=400)
