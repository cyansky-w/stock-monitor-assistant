"""对话历史管理服务"""
from typing import List, Dict, Optional
from sqlalchemy import select, delete, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ai_conversation import AIConversation
from app.config import settings
import uuid
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ConversationService:
    """对话历史服务类"""
    
    @staticmethod
    async def save_message(
        db: AsyncSession,
        user_id: uuid.UUID,
        session_id: uuid.UUID,
        role: str,
        content: str,
        model: Optional[str] = None,
        extra_data: Optional[Dict] = None
    ) -> AIConversation:
        """保存对话消息"""
        conversation = AIConversation(
            user_id=user_id,
            session_id=session_id,
            role=role,
            content=content,
            model=model,
            extra_data=extra_data or {}
        )
        db.add(conversation)
        await db.commit()
        await db.refresh(conversation)
        return conversation
    
    @staticmethod
    async def get_history(
        db: AsyncSession,
        session_id: uuid.UUID,
        limit: int = 50,
        offset: int = 0
    ) -> List[AIConversation]:
        """获取会话历史"""
        query = (
            select(AIConversation)
            .where(AIConversation.session_id == session_id)
            .order_by(AIConversation.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_context(
        db: AsyncSession,
        session_id: uuid.UUID,
        max_messages: Optional[int] = None
    ) -> List[Dict]:
        """获取最近N轮对话作为上下文"""
        limit = max_messages or settings.AI_MAX_CONTEXT_MESSAGES
        
        query = (
            select(AIConversation)
            .where(AIConversation.session_id == session_id)
            .order_by(AIConversation.created_at.desc())
            .limit(limit * 2)  # 每轮2条消息（user + assistant）
        )
        result = await db.execute(query)
        messages = result.scalars().all()
        
        # 反转顺序，从旧到新
        messages = list(reversed(messages))
        
        # 转换为字典格式
        context = [
            {
                "role": msg.role,
                "content": msg.content
            }
            for msg in messages
        ]
        
        return context
    
    @staticmethod
    async def delete_session(
        db: AsyncSession,
        session_id: uuid.UUID,
        user_id: uuid.UUID
    ) -> bool:
        """删除会话（需验证用户身份）"""
        query = delete(AIConversation).where(
            and_(
                AIConversation.session_id == session_id,
                AIConversation.user_id == user_id
            )
        )
        result = await db.execute(query)
        await db.commit()
        return result.rowcount > 0
    
    @staticmethod
    async def get_user_sessions(
        db: AsyncSession,
        user_id: uuid.UUID,
        limit: int = 20,
        offset: int = 0
    ) -> List[Dict]:
        """获取用户的所有会话（按最后活动时间排序）"""
        # 子查询：获取每个session的最后消息时间
        subquery = (
            select(
                AIConversation.session_id,
                func.max(AIConversation.created_at).label("last_activity"),
                func.count(AIConversation.id).label("message_count")
            )
            .where(AIConversation.user_id == user_id)
            .group_by(AIConversation.session_id)
            .subquery()
        )
        
        # 主查询
        query = (
            select(
                AIConversation.session_id,
                subquery.c.last_activity,
                subquery.c.message_count,
                AIConversation.content.label("first_message")
            )
            .join(
                subquery,
                AIConversation.session_id == subquery.c.session_id
            )
            .where(
                and_(
                    AIConversation.user_id == user_id,
                    AIConversation.role == "user"
                )
            )
            .distinct(AIConversation.session_id)
            .order_by(subquery.c.last_activity.desc())
            .limit(limit)
            .offset(offset)
        )
        
        result = await db.execute(query)
        return [
            {
                "session_id": str(row.session_id),
                "last_activity": row.last_activity.isoformat(),
                "message_count": row.message_count,
                "preview": row.first_message[:50] + "..." if len(row.first_message) > 50 else row.first_message
            }
            for row in result
        ]
    
    # ========== 管理后台方法 ==========
    
    @staticmethod
    async def get_all_conversations(
        db: AsyncSession,
        limit: int = 50,
        offset: int = 0,
        user_id: Optional[uuid.UUID] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        model: Optional[str] = None
    ) -> tuple[List[AIConversation], int]:
        """获取所有对话记录（管理后台）"""
        # 构建查询条件
        conditions = []
        if user_id:
            conditions.append(AIConversation.user_id == user_id)
        if start_date:
            conditions.append(AIConversation.created_at >= start_date)
        if end_date:
            conditions.append(AIConversation.created_at <= end_date)
        if model:
            conditions.append(AIConversation.model == model)
        
        # 查询记录
        query = select(AIConversation)
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(AIConversation.created_at.desc())
        
        # 获取总数
        count_query = select(func.count()).select_from(AIConversation)
        if conditions:
            count_query = count_query.where(and_(*conditions))
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # 获取分页数据
        query = query.limit(limit).offset(offset)
        result = await db.execute(query)
        conversations = result.scalars().all()
        
        return conversations, total
    
    @staticmethod
    async def get_stats(db: AsyncSession) -> Dict:
        """获取统计数据（管理后台）"""
        # 今日对话数
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        today_query = select(func.count()).select_from(AIConversation).where(
            AIConversation.created_at >= today_start
        )
        today_result = await db.execute(today_query)
        today_count = today_result.scalar()
        
        # 总对话数
        total_query = select(func.count()).select_from(AIConversation)
        total_result = await db.execute(total_query)
        total_count = total_result.scalar()
        
        # 活跃用户数（今日）
        active_users_query = select(func.count(func.distinct(AIConversation.user_id))).where(
            AIConversation.created_at >= today_start
        )
        active_users_result = await db.execute(active_users_query)
        active_users = active_users_result.scalar()
        
        # 最常用模型
        model_query = (
            select(
                AIConversation.model,
                func.count(AIConversation.id).label("count")
            )
            .where(AIConversation.model.isnot(None))
            .group_by(AIConversation.model)
            .order_by(func.count(AIConversation.id).desc())
            .limit(5)
        )
        model_result = await db.execute(model_query)
        popular_models = [
            {"model": row.model, "count": row.count}
            for row in model_result
        ]
        
        return {
            "today_conversations": today_count,
            "total_conversations": total_count,
            "active_users_today": active_users,
            "popular_models": popular_models
        }


# 全局对话服务实例
conversation_service = ConversationService()

