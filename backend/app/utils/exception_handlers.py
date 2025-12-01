"""全局异常处理器"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from sqlalchemy.exc import SQLAlchemyError
import logging

from .exceptions import BusinessException, ErrorCode

logger = logging.getLogger(__name__)


async def business_exception_handler(request: Request, exc: BusinessException):
    """业务异常处理器"""
    logger.warning(
        f"业务异常 [{exc.code}]: {exc.message} - "
        f"Path: {request.url.path} - Method: {request.method}"
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "code": exc.code,
            "message": exc.message,
            "details": exc.details,
        },
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Pydantic数据验证异常处理器"""
    errors = exc.errors()
    
    # 提取第一个错误的详细信息
    first_error = errors[0] if errors else {}
    field_parts = [str(loc) for loc in first_error.get("loc", [])]
    field = ".".join(field_parts) if field_parts else ""
    msg = first_error.get("msg", "数据验证失败")
    
    # 构建友好的错误消息
    if field:
        # 去掉 body. 前缀，使字段名更清晰
        field_display = field.replace("body.", "")
        error_message = f"{field_display}: {msg}"
    else:
        error_message = msg
    
    logger.warning(
        f"数据验证失败: {error_message} - "
        f"Path: {request.url.path} - Errors: {len(errors)}"
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "code": ErrorCode.VALIDATION_ERROR,
            "message": error_message,
            "details": errors,
        },
    )


async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    """数据库异常处理器"""
    logger.error(
        f"数据库错误: {str(exc)} - "
        f"Path: {request.url.path}",
        exc_info=True
    )
    
    # 生产环境不暴露数据库错误详情
    details = None
    if logger.level == logging.DEBUG:
        details = str(exc)
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "code": ErrorCode.DATABASE_ERROR,
            "message": "数据库操作失败，请稍后重试",
            "details": details,
        },
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """通用异常处理器 - 捕获所有未处理的异常"""
    logger.error(
        f"未捕获的异常: {type(exc).__name__}: {str(exc)} - "
        f"Path: {request.url.path}",
        exc_info=True
    )
    
    # 生产环境不暴露异常详情
    details = None
    if logger.level == logging.DEBUG:
        details = {
            "type": type(exc).__name__,
            "message": str(exc),
        }
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "code": ErrorCode.UNKNOWN_ERROR,
            "message": "服务器内部错误，请稍后重试",
            "details": details,
        },
    )

