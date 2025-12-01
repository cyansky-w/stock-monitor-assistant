"""AI对话历史模型"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.sql import func
from app.models.database import Base
import uuid


class AIConversation(Base):
    """AI对话历史表"""
    __tablename__ = "ai_conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    session_id = Column(UUID(as_uuid=True), nullable=False, index=True, default=uuid.uuid4)
    role = Column(String(20), nullable=False)  # user/assistant
    content = Column(Text, nullable=False)
    model = Column(String(100))  # 使用的模型名称
    extra_data = Column(JSONB, default={})  # 额外信息（如token消耗等）
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    def __repr__(self):
        return f"<AIConversation(id={self.id}, user_id={self.user_id}, role={self.role})>"

