"""管理后台API"""
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.models.database import get_async_session
from app.models.user import User
from app.services.users import current_superuser
from app.services.conversation_service import conversation_service
from pydantic import BaseModel, EmailStr
from datetime import datetime
import uuid

# 导入异常类
from app.utils.exceptions import (
    UserNotFoundException,
    CannotDeleteSelfException,
    SuccessResponse,
)

router = APIRouter(prefix="/admin", tags=["admin"])


class UserResponse(BaseModel):
    """用户响应模型"""
    id: uuid.UUID
    email: EmailStr
    username: Optional[str] = None
    role: str
    is_active: bool
    is_superuser: bool
    is_verified: bool
    license_key: Optional[str] = None
    subscription_end: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserListResponse(BaseModel):
    """用户列表响应"""
    total: int
    users: List[UserResponse]


class UserUpdateRequest(BaseModel):
    """用户更新请求"""
    username: Optional[str] = None
    role: Optional[str] = None
    is_active: Optional[bool] = None
    is_superuser: Optional[bool] = None
    is_verified: Optional[bool] = None
    license_key: Optional[str] = None
    subscription_end: Optional[datetime] = None


class StatsResponse(BaseModel):
    """统计信息响应"""
    total_users: int
    active_users: int
    admin_users: int
    free_users: int
    pro_users: int


@router.get("/users", response_model=UserListResponse)
async def get_users(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取用户列表（仅超级管理员）"""
    
    # 构建查询
    query = select(User)
    
    # 搜索条件
    if search:
        query = query.where(
            (User.email.ilike(f"%{search}%")) |
            (User.username.ilike(f"%{search}%"))
        )
    
    # 角色筛选
    if role:
        query = query.where(User.role == role)
    
    # 状态筛选
    if is_active is not None:
        query = query.where(User.is_active == is_active)
    
    # 获取总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await session.execute(count_query)
    total = total_result.scalar()
    
    # 分页
    query = query.offset(skip).limit(limit).order_by(User.created_at.desc())
    
    result = await session.execute(query)
    users = result.scalars().all()
    
    return UserListResponse(
        total=total,
        users=[UserResponse.model_validate(user) for user in users]
    )


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取用户详情（仅超级管理员）"""
    
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise UserNotFoundException()
    
    return UserResponse.model_validate(user)


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: uuid.UUID,
    data: UserUpdateRequest,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """更新用户信息（仅超级管理员）"""
    
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise UserNotFoundException()
    
    # 更新字段
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    await session.commit()
    await session.refresh(user)
    
    return UserResponse.model_validate(user)


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: uuid.UUID,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """删除用户（仅超级管理员）"""
    
    # 不能删除自己
    if user_id == current_user.id:
        raise CannotDeleteSelfException()
    
    result = await session.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if not user:
        raise UserNotFoundException()
    
    await session.delete(user)
    await session.commit()
    
    return SuccessResponse(
        message="删除成功",
        data={"deleted_user_id": str(user_id)}
    )


@router.get("/stats", response_model=StatsResponse)
async def get_stats(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取统计信息（仅超级管理员）"""
    
    # 总用户数
    total_result = await session.execute(select(func.count(User.id)))
    total_users = total_result.scalar()
    
    # 激活用户数
    active_result = await session.execute(
        select(func.count(User.id)).where(User.is_active == True)
    )
    active_users = active_result.scalar()
    
    # 管理员数
    admin_result = await session.execute(
        select(func.count(User.id)).where(User.is_superuser == True)
    )
    admin_users = admin_result.scalar()
    
    # 免费用户数
    free_result = await session.execute(
        select(func.count(User.id)).where(User.role == "FREE")
    )
    free_users = free_result.scalar()
    
    # 专业用户数
    pro_result = await session.execute(
        select(func.count(User.id)).where(User.role == "PRO")
    )
    pro_users = pro_result.scalar()
    
    return StatsResponse(
        total_users=total_users,
        active_users=active_users,
        admin_users=admin_users,
        free_users=free_users,
        pro_users=pro_users,
    )


# ========== AI对话管理接口 ==========

class AIConversationResponse(BaseModel):
    """AI对话响应"""
    id: int
    user_id: uuid.UUID
    session_id: uuid.UUID
    role: str
    content: str
    model: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class AIConversationListResponse(BaseModel):
    """AI对话列表响应"""
    total: int
    conversations: List[AIConversationResponse]


class AIStatsResponse(BaseModel):
    """AI统计信息响应"""
    today_conversations: int
    total_conversations: int
    active_users_today: int
    popular_models: List[dict]


@router.get("/ai/conversations", response_model=AIConversationListResponse)
async def get_ai_conversations(
    skip: int = 0,
    limit: int = 50,
    user_id: Optional[uuid.UUID] = Query(None),
    model: Optional[str] = Query(None),
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime] = Query(None),
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取所有用户的AI对话记录（仅超级管理员）"""
    
    conversations, total = await conversation_service.get_all_conversations(
        db=session,
        limit=limit,
        offset=skip,
        user_id=user_id,
        start_date=start_date,
        end_date=end_date,
        model=model
    )
    
    return AIConversationListResponse(
        total=total,
        conversations=[AIConversationResponse.model_validate(conv) for conv in conversations]
    )


@router.get("/ai/conversations/{conversation_id}", response_model=AIConversationResponse)
async def get_ai_conversation(
    conversation_id: int,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取单条对话详情（仅超级管理员）"""
    from app.models.ai_conversation import AIConversation
    
    result = await session.execute(
        select(AIConversation).where(AIConversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    
    if not conversation:
        raise UserNotFoundException(detail="对话记录不存在")
    
    return AIConversationResponse.model_validate(conversation)


@router.get("/ai/stats", response_model=AIStatsResponse)
async def get_ai_stats(
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取AI使用统计（仅超级管理员）"""
    
    stats = await conversation_service.get_stats(session)
    
    return AIStatsResponse(**stats)


@router.get("/users/{user_id}/conversations", response_model=AIConversationListResponse)
async def get_user_ai_conversations(
    user_id: uuid.UUID,
    skip: int = 0,
    limit: int = 50,
    session: AsyncSession = Depends(get_async_session),
    current_user: User = Depends(current_superuser),
):
    """获取指定用户的AI对话记录（仅超级管理员）"""
    
    conversations, total = await conversation_service.get_all_conversations(
        db=session,
        limit=limit,
        offset=skip,
        user_id=user_id
    )
    
    return AIConversationListResponse(
        total=total,
        conversations=[AIConversationResponse.model_validate(conv) for conv in conversations]
    )

