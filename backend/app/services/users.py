"""FastAPI-Users实例"""
import uuid
from fastapi_users import FastAPIUsers
from app.models.user import User
from app.services.auth_backend import auth_backend
from app.services.user_manager import get_user_manager


# 创建FastAPI-Users实例
fastapi_users = FastAPIUsers[User, uuid.UUID](
    get_user_manager,
    [auth_backend],
)

# 当前用户依赖
current_active_user = fastapi_users.current_user(active=True)
current_superuser = fastapi_users.current_user(active=True, superuser=True)

