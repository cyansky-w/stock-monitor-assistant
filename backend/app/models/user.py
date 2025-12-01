"""用户模型"""
from fastapi_users.db import SQLAlchemyBaseUserTableUUID
from sqlalchemy import String, Boolean, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime, timezone
from typing import Optional
from app.models.database import Base


class User(SQLAlchemyBaseUserTableUUID, Base):
    """用户表
    
    包含FastAPI-Users的基础字段：
    - id (UUID): 主键
    - email: 邮箱
    - hashed_password: 哈希密码
    - is_active: 是否激活
    - is_superuser: 是否超级用户
    - is_verified: 是否验证邮箱
    
    预留字段（当前版本不验证）：
    - role: 用户角色
    - license_key: License密钥
    - subscription_end: 订阅结束时间
    """
    
    __tablename__ = "users"
    
    # 用户信息
    username: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="用户名"
    )
    
    # 预留字段（不验证，不限制功能）
    role: Mapped[str] = mapped_column(
        String(20),
        default="FREE",
        comment="用户角色（预留字段）"
    )
    
    license_key: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
        comment="License密钥（预留字段）"
    )
    
    subscription_end: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="订阅结束时间（预留字段）"
    )
    
    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        comment="创建时间"
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        comment="更新时间"
    )
    
    # 索引定义
    __table_args__ = (
        Index('idx_users_email', 'email'),
        Index('idx_users_role', 'role'),
        Index('idx_users_created_at', 'created_at'),
    )

