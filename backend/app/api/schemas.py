"""API数据模式"""
from fastapi_users import schemas
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
import uuid


class UserRead(schemas.BaseUser[uuid.UUID]):
    """用户读取模式"""
    username: Optional[str] = None
    role: str = "FREE"
    license_key: Optional[str] = None
    subscription_end: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class UserCreate(schemas.BaseUserCreate):
    """用户创建模式"""
    username: Optional[str] = None
    role: str = "FREE"


class UserUpdate(schemas.BaseUserUpdate):
    """用户更新模式"""
    username: Optional[str] = None


# 响应模式
class ResponseModel(BaseModel):
    """标准响应模式"""
    code: int = 200
    message: str = "操作成功"
    data: Optional[dict] = None


class LoginResponse(BaseModel):
    """登录响应"""
    access_token: str
    token_type: str = "bearer"
    user: UserRead


# AI对话相关模式
class ChatRequest(BaseModel):
    """对话请求"""
    message: str
    session_id: Optional[uuid.UUID] = None
    model: Optional[str] = None


class ChatResponse(BaseModel):
    """对话响应"""
    content: str
    session_id: uuid.UUID
    model: str


class ConversationMessage(BaseModel):
    """对话消息"""
    id: int
    role: str
    content: str
    model: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ConversationHistoryResponse(BaseModel):
    """对话历史响应"""
    session_id: uuid.UUID
    messages: list[ConversationMessage]
    total: int


class SessionInfo(BaseModel):
    """会话信息"""
    session_id: str
    last_activity: str
    message_count: int
    preview: str


class ModelsResponse(BaseModel):
    """可用模型列表响应"""
    models: list[str]
    default_model: str


# 用户配置相关模式
class UserConfigRead(BaseModel):
    """用户配置读取模式"""
    user_id: uuid.UUID
    deploy_mode: str
    push_enabled: bool
    market_open_notify: bool
    theme: str
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    openai_model: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class UserConfigUpdate(BaseModel):
    """用户配置更新模式"""
    deploy_mode: Optional[str] = None
    push_enabled: Optional[bool] = None
    market_open_notify: Optional[bool] = None
    theme: Optional[str] = None
    openai_api_key: Optional[str] = None
    openai_base_url: Optional[str] = None
    openai_model: Optional[str] = None