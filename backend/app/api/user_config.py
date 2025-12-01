"""用户配置API接口"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.database import get_async_session
from app.models.user import User
from app.services.users import current_active_user
from app.services.user_config_service import user_config_service
from app.api.schemas import UserConfigRead, UserConfigUpdate, ResponseModel
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/user/config", tags=["User Config"])


@router.get("", response_model=UserConfigRead)
async def get_user_config(
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """获取当前用户的配置"""
    try:
        config = await user_config_service.get_or_create_user_config(db, user.id)
        return UserConfigRead.model_validate(config)
    except Exception as e:
        logger.error(f"获取用户配置失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取配置失败: {str(e)}"
        )


@router.put("", response_model=UserConfigRead)
async def update_user_config(
    config_update: UserConfigUpdate,
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """更新当前用户的配置"""
    try:
        # 构建更新数据，过滤掉 None 值
        update_data = {
            k: v for k, v in config_update.model_dump().items() 
            if v is not None
        }
        
        # 更新配置
        config = await user_config_service.update_user_config(
            db, 
            user.id, 
            **update_data
        )
        
        return UserConfigRead.model_validate(config)
    except Exception as e:
        logger.error(f"更新用户配置失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新配置失败: {str(e)}"
        )


@router.delete("/ai-credentials", response_model=ResponseModel)
async def clear_ai_credentials(
    user: User = Depends(current_active_user),
    db: AsyncSession = Depends(get_async_session)
):
    """清除用户的AI配置（API Key和Base URL）
    
    删除本地加密文件，清除后将使用系统默认配置
    """
    try:
        await user_config_service.clear_ai_config(db, user.id)
        
        return ResponseModel(message="AI配置已清除（本地文件已删除），将使用系统默认配置")
    except Exception as e:
        logger.error(f"清除AI配置失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"清除AI配置失败: {str(e)}"
        )

