"""AI对话API接口"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import get_async_session
from app.models.user import User
from app.services.users import current_active_user
from app.services.ai_service import ai_service
from app.services.conversation_service import conversation_service
from app.services.user_config_service import user_config_service
from app.api.schemas import (
    ChatRequest,
    ChatResponse,
    ConversationHistoryResponse,
    ConversationMessage,
    SessionInfo,
    ModelsResponse,
    ResponseModel
)
from app.config import settings
import uuid
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """普通对话（非流式）"""
    try:
        # 生成或使用现有 session_id
        session_id = request.session_id or uuid.uuid4()
        
        # 获取上下文
        context = await conversation_service.get_context(db, session_id)
        
        # 获取用户配置
        user_config = await user_config_service.get_or_create_user_config(db, user.id)
        
        # 保存用户消息
        await conversation_service.save_message(
            db=db,
            user_id=user.id,
            session_id=session_id,
            role="user",
            content=request.message,
            model=request.model
        )
        
        # 调用AI（使用用户个人配置）
        response_content = await ai_service.chat(
            message=request.message,
            context=context,
            model=request.model or user_config.openai_model,
            api_key=user_config.openai_api_key,
            base_url=user_config.openai_base_url
        )
        
        # 确定使用的模型
        used_model = request.model or user_config.openai_model or settings.OPENAI_MODEL
        
        # 保存AI响应
        await conversation_service.save_message(
            db=db,
            user_id=user.id,
            session_id=session_id,
            role="assistant",
            content=response_content,
            model=used_model
        )
        
        return ChatResponse(
            content=response_content,
            session_id=session_id,
            model=used_model
        )
        
    except Exception as e:
        logger.error(f"Chat error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"对话失败: {str(e)}"
        )


@router.post("/chat/stream")
async def chat_stream(
    request: ChatRequest,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """流式对话（SSE）"""
    
    async def generate():
        """生成器函数"""
        try:
            # 生成或使用现有 session_id
            session_id = request.session_id or uuid.uuid4()
            
            # 获取上下文
            context = await conversation_service.get_context(db, session_id)
            
            # 获取用户配置
            user_config = await user_config_service.get_or_create_user_config(db, user.id)
            
            # 保存用户消息
            await conversation_service.save_message(
                db=db,
                user_id=user.id,
                session_id=session_id,
                role="user",
                content=request.message,
                model=request.model
            )
            
            # 发送会话ID
            yield f"data: {json.dumps({'type': 'session_id', 'session_id': str(session_id)})}\n\n"
            
            # 收集完整响应
            full_response = ""
            
            # 流式调用AI（使用用户个人配置）
            async for chunk in ai_service.chat_stream(
                message=request.message,
                context=context,
                model=request.model or user_config.openai_model,
                api_key=user_config.openai_api_key,
                base_url=user_config.openai_base_url
            ):
                full_response += chunk
                # 发送chunk
                yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"
            
            # 确定使用的模型
            used_model = request.model or user_config.openai_model or settings.OPENAI_MODEL
            
            # 保存AI完整响应
            await conversation_service.save_message(
                db=db,
                user_id=user.id,
                session_id=session_id,
                role="assistant",
                content=full_response,
                model=used_model
            )
            
            # 发送结束标志
            yield f"data: {json.dumps({'type': 'done'})}\n\n"
            
        except Exception as e:
            logger.error(f"Stream chat error: {str(e)}")
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/history/{session_id}", response_model=ConversationHistoryResponse)
async def get_history(
    session_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """获取对话历史"""
    try:
        messages = await conversation_service.get_history(
            db=db,
            session_id=session_id,
            limit=limit,
            offset=offset
        )
        
        # 验证用户权限（检查第一条消息的用户ID）
        if messages and messages[0].user_id != user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权访问此会话"
            )
        
        return ConversationHistoryResponse(
            session_id=session_id,
            messages=[ConversationMessage.model_validate(msg) for msg in messages],
            total=len(messages)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Get history error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取历史失败: {str(e)}"
        )


@router.delete("/session/{session_id}", response_model=ResponseModel)
async def delete_session(
    session_id: uuid.UUID,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """删除会话"""
    try:
        success = await conversation_service.delete_session(
            db=db,
            session_id=session_id,
            user_id=user.id
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="会话不存在或无权删除"
            )
        
        return ResponseModel(message="会话删除成功")
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete session error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"删除会话失败: {str(e)}"
        )


@router.get("/sessions", response_model=list[SessionInfo])
async def get_sessions(
    limit: int = 20,
    offset: int = 0,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """获取用户的所有会话列表"""
    try:
        sessions = await conversation_service.get_user_sessions(
            db=db,
            user_id=user.id,
            limit=limit,
            offset=offset
        )
        
        return [SessionInfo(**session) for session in sessions]
        
    except Exception as e:
        logger.error(f"Get sessions error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取会话列表失败: {str(e)}"
        )


@router.get("/models", response_model=ModelsResponse)
async def get_models(user: User = Depends(current_active_user)):
    """获取可用模型列表"""
    return ModelsResponse(
        models=ai_service.get_available_models(),
        default_model=settings.OPENAI_MODEL
    )

