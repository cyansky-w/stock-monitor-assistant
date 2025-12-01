"""统一异常处理（简化版 - 无国际化）"""
from typing import Any, Optional
from fastapi import HTTPException, status
from pydantic import BaseModel


class ErrorCode:
    """错误码定义"""
    
    # 通用错误 (1000-1999)
    SUCCESS = 0
    UNKNOWN_ERROR = 1000
    VALIDATION_ERROR = 1001
    DATABASE_ERROR = 1002
    
    # 认证错误 (2000-2999)
    UNAUTHORIZED = 2000
    TOKEN_EXPIRED = 2001
    LOGIN_FAILED = 2003
    ACCOUNT_DISABLED = 2004
    ACCOUNT_NOT_VERIFIED = 2005
    
    # 权限错误 (3000-3999)
    FORBIDDEN = 3000
    PERMISSION_DENIED = 3001
    
    # 资源错误 (4000-4999)
    NOT_FOUND = 4000
    USER_NOT_FOUND = 4001
    STOCK_NOT_FOUND = 4002
    WATCHLIST_NOT_FOUND = 4003
    
    # 业务错误 (5000-5999)
    USER_ALREADY_EXISTS = 5000
    EMAIL_ALREADY_EXISTS = 5001
    USERNAME_ALREADY_EXISTS = 5002
    CANNOT_DELETE_SELF = 5003
    INVALID_OPERATION = 5004
    QUOTA_EXCEEDED = 5005
    
    # 数据验证错误 (6000-6999)
    INVALID_EMAIL = 6000
    INVALID_PASSWORD = 6001
    INVALID_PHONE = 6002
    INVALID_STOCK_CODE = 6003


class ErrorResponse(BaseModel):
    """错误响应模型"""
    success: bool = False
    code: int
    message: str
    details: Optional[Any] = None


class SuccessResponse(BaseModel):
    """成功响应模型"""
    success: bool = True
    code: int = 0
    message: str = "操作成功"
    data: Optional[Any] = None


class BusinessException(HTTPException):
    """业务异常基类"""
    
    def __init__(
        self,
        message: str,
        code: int,
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Optional[Any] = None,
    ):
        self.code = code
        self.message = message
        self.details = details
        super().__init__(status_code=status_code, detail=message)


# ============= 具体异常类 =============

class NotFoundException(BusinessException):
    """资源不存在"""
    def __init__(self, message: str = "资源不存在", code: int = ErrorCode.NOT_FOUND):
        super().__init__(
            message=message,
            code=code,
            status_code=status.HTTP_404_NOT_FOUND,
        )


class UserNotFoundException(BusinessException):
    """用户不存在"""
    def __init__(self):
        super().__init__(
            message="用户不存在",
            code=ErrorCode.USER_NOT_FOUND,
            status_code=status.HTTP_404_NOT_FOUND,
        )


class StockNotFoundException(BusinessException):
    """股票不存在"""
    def __init__(self, stock_code: str = ""):
        msg = f"股票 {stock_code} 不存在" if stock_code else "股票不存在"
        super().__init__(
            message=msg,
            code=ErrorCode.STOCK_NOT_FOUND,
            status_code=status.HTTP_404_NOT_FOUND,
        )


class UnauthorizedException(BusinessException):
    """未授权"""
    def __init__(self, message: str = "登录已过期，请重新登录"):
        super().__init__(
            message=message,
            code=ErrorCode.UNAUTHORIZED,
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class TokenExpiredException(BusinessException):
    """Token过期"""
    def __init__(self):
        super().__init__(
            message="登录已过期，请重新登录",
            code=ErrorCode.TOKEN_EXPIRED,
            status_code=status.HTTP_401_UNAUTHORIZED,
        )


class ForbiddenException(BusinessException):
    """权限不足"""
    def __init__(self, message: str = "权限不足"):
        super().__init__(
            message=message,
            code=ErrorCode.FORBIDDEN,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class PermissionDeniedException(BusinessException):
    """没有权限"""
    def __init__(self, message: str = "没有权限执行此操作"):
        super().__init__(
            message=message,
            code=ErrorCode.PERMISSION_DENIED,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class EmailAlreadyExistsException(BusinessException):
    """邮箱已存在"""
    def __init__(self):
        super().__init__(
            message="该邮箱已被注册",
            code=ErrorCode.EMAIL_ALREADY_EXISTS,
            status_code=status.HTTP_409_CONFLICT,
        )


class UsernameAlreadyExistsException(BusinessException):
    """用户名已存在"""
    def __init__(self):
        super().__init__(
            message="该用户名已被使用",
            code=ErrorCode.USERNAME_ALREADY_EXISTS,
            status_code=status.HTTP_409_CONFLICT,
        )


class CannotDeleteSelfException(BusinessException):
    """不能删除自己"""
    def __init__(self):
        super().__init__(
            message="不能删除自己的账号",
            code=ErrorCode.CANNOT_DELETE_SELF,
            status_code=status.HTTP_400_BAD_REQUEST,
        )


class QuotaExceededException(BusinessException):
    """配额超限"""
    def __init__(self, resource: str = "资源"):
        super().__init__(
            message=f"{resource}已超出配额限制",
            code=ErrorCode.QUOTA_EXCEEDED,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class ValidationException(BusinessException):
    """数据验证失败"""
    def __init__(self, message: str, details: Optional[Any] = None):
        super().__init__(
            message=message,
            code=ErrorCode.VALIDATION_ERROR,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=details,
        )


class InvalidPasswordException(BusinessException):
    """密码格式错误"""
    def __init__(self, reason: str = "密码格式不正确"):
        super().__init__(
            message=reason,
            code=ErrorCode.INVALID_PASSWORD,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


class InvalidEmailException(BusinessException):
    """邮箱格式错误"""
    def __init__(self):
        super().__init__(
            message="邮箱格式不正确",
            code=ErrorCode.INVALID_EMAIL,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


class InvalidStockCodeException(BusinessException):
    """股票代码格式错误"""
    def __init__(self):
        super().__init__(
            message="股票代码格式不正确",
            code=ErrorCode.INVALID_STOCK_CODE,
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        )


class AccountDisabledException(BusinessException):
    """账号已禁用"""
    def __init__(self):
        super().__init__(
            message="账号已被禁用，请联系管理员",
            code=ErrorCode.ACCOUNT_DISABLED,
            status_code=status.HTTP_403_FORBIDDEN,
        )


class AccountNotVerifiedException(BusinessException):
    """账号未验证"""
    def __init__(self):
        super().__init__(
            message="账号未验证，请先验证邮箱",
            code=ErrorCode.ACCOUNT_NOT_VERIFIED,
            status_code=status.HTTP_403_FORBIDDEN,
        )

