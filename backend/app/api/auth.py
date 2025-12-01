"""认证API路由"""
from fastapi import APIRouter, Depends, HTTPException
from app.services.users import fastapi_users, current_active_user
from app.services.auth_backend import auth_backend
from app.api.schemas import UserRead, UserCreate, UserUpdate
from app.models.user import User
from app.services.response_messages import get_message

# 创建路由器
router = APIRouter()

# 注册FastAPI-Users的认证路由
# 登录路由: POST /auth/login
# 登出路由: POST /auth/logout
auth_router = fastapi_users.get_auth_router(auth_backend)
router.include_router(auth_router, prefix="/auth", tags=["认证"])

# 注册路由: POST /auth/register
register_router = fastapi_users.get_register_router(UserRead, UserCreate)
router.include_router(register_router, prefix="/auth", tags=["认证"])

# 用户信息路由: GET /auth/me, PATCH /auth/me
users_router = fastapi_users.get_users_router(UserRead, UserUpdate)
router.include_router(users_router, prefix="/auth", tags=["用户"])


@router.get("/auth/me/detail", response_model=UserRead, tags=["用户"])
async def get_current_user_detail(
    user: User = Depends(current_active_user)
):
    """获取当前用户详细信息（包含所有字段）"""
    return user

