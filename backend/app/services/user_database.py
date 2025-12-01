"""用户数据库访问"""
from fastapi import Depends
from fastapi_users_db_sqlalchemy import SQLAlchemyUserDatabase
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.database import get_async_session


async def get_user_db(session: AsyncSession = Depends(get_async_session)):
    """获取用户数据库访问对象"""
    yield SQLAlchemyUserDatabase(session, User)

