"""用户管理服务"""
from typing import Optional
from fastapi import Depends, Request
from fastapi_users import BaseUserManager, UUIDIDMixin
from app.models.user import User
from app.models.user_config import UserConfig
from app.models.database import get_async_session, async_session_maker
from app.config import settings
import uuid
import logging

logger = logging.getLogger(__name__)


class UserManager(UUIDIDMixin, BaseUserManager[User, uuid.UUID]):
    """用户管理器"""
    
    reset_password_token_secret = settings.SECRET_KEY
    verification_token_secret = settings.SECRET_KEY

    async def on_after_register(self, user: User, request: Optional[Request] = None):
        """用户注册后的钩子"""
        logger.info(f"用户注册成功: {user.id} - {user.email}")
        
        # 设置默认角色
        if not user.role:
            user.role = settings.DEFAULT_USER_ROLE
        
        # 自动创建用户配置
        try:
            async with async_session_maker() as session:
                # 检查配置是否已存在
                from sqlalchemy import select
                result = await session.execute(
                    select(UserConfig).where(UserConfig.user_id == user.id)
                )
                existing_config = result.scalar_one_or_none()
                
                if not existing_config:
                    config = UserConfig(user_id=user.id)
                    session.add(config)
                    await session.commit()
                    logger.info(f"用户配置创建成功: {user.id}")
        except Exception as e:
            logger.error(f"创建用户配置失败: {user.id} - {str(e)}")

    async def on_after_forgot_password(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        """忘记密码后的钩子"""
        logger.info(f"用户请求重置密码: {user.id} - {user.email}")

    async def on_after_request_verify(
        self, user: User, token: str, request: Optional[Request] = None
    ):
        """请求验证邮箱后的钩子"""
        logger.info(f"用户请求验证邮箱: {user.id} - {user.email}")


async def get_user_manager(session=Depends(get_async_session)):
    """获取用户管理器依赖"""
    from app.services.user_database import get_user_db
    user_db = await anext(get_user_db(session))
    yield UserManager(user_db)

