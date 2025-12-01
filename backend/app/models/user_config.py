"""用户配置模型"""
from sqlalchemy import String, Boolean, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime, timezone
from typing import Optional
import uuid
from app.models.database import Base


class UserConfig(Base):
    """用户配置表
    
    存储用户个性化配置
    包含预留字段：deploy_mode等
    """
    
    __tablename__ = "user_configs"
    
    # 主键（关联用户ID）
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True,
        comment="用户ID"
    )
    
    # 部署模式（预留字段）
    deploy_mode: Mapped[str] = mapped_column(
        String(20),
        default="cloud",
        comment="部署模式（cloud/local/hybrid）预留字段"
    )
    
    # 通知配置
    push_enabled: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        comment="是否启用推送通知"
    )
    
    market_open_notify: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        comment="是否推送开盘提醒"
    )
    
    # 界面配置
    theme: Mapped[str] = mapped_column(
        String(20),
        default="light",
        comment="主题（light/dark）"
    )
    
    # AI 配置（用户个人）
    openai_api_key: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        default=None,
        comment="用户个人的OpenAI API Key（可选，不填则使用系统默认）"
    )
    
    openai_base_url: Mapped[Optional[str]] = mapped_column(
        String(255),
        nullable=True,
        default=None,
        comment="用户个人的OpenAI Base URL（可选，不填则使用系统默认）"
    )
    
    openai_model: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        default=None,
        comment="用户偏好的AI模型（可选，不填则使用系统默认）"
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
        Index('idx_user_configs_user_id', 'user_id'),
    )

