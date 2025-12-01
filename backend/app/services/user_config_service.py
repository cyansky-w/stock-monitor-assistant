"""用户配置服务

策略：
- 敏感数据（API Key等）存储在本地加密文件中
- 非敏感配置（主题、通知等）存储在数据库中
"""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user_config import UserConfig
from app.services.local_config_storage import local_config_storage
import uuid
import logging

logger = logging.getLogger(__name__)


class UserConfigService:
    """用户配置服务类"""
    
    async def get_user_config(
        self, 
        db: AsyncSession, 
        user_id: uuid.UUID
    ) -> Optional[UserConfig]:
        """获取用户配置
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            
        Returns:
            用户配置对象，如果不存在则返回None
        """
        try:
            result = await db.execute(
                select(UserConfig).where(UserConfig.user_id == user_id)
            )
            return result.scalar_one_or_none()
        except Exception as e:
            logger.error(f"获取用户配置失败: {user_id} - {str(e)}")
            raise
    
    async def create_user_config(
        self, 
        db: AsyncSession, 
        user_id: uuid.UUID
    ) -> UserConfig:
        """创建用户配置
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            
        Returns:
            创建的用户配置对象
        """
        try:
            config = UserConfig(user_id=user_id)
            db.add(config)
            await db.commit()
            await db.refresh(config)
            logger.info(f"用户配置创建成功: {user_id}")
            return config
        except Exception as e:
            await db.rollback()
            logger.error(f"创建用户配置失败: {user_id} - {str(e)}")
            raise
    
    async def update_user_config(
        self, 
        db: AsyncSession, 
        user_id: uuid.UUID,
        **kwargs
    ) -> UserConfig:
        """更新用户配置
        
        敏感字段（API Key等）保存到本地文件，其他字段保存到数据库
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            **kwargs: 要更新的字段
            
        Returns:
            更新后的用户配置对象
        """
        try:
            # 获取现有配置
            config = await self.get_user_config(db, user_id)
            
            # 如果配置不存在，先创建
            if not config:
                config = await self.create_user_config(db, user_id)
            
            # 分离敏感字段和普通字段
            sensitive_fields = {}
            normal_fields = {}
            
            for key, value in kwargs.items():
                if key in ['openai_api_key', 'openai_base_url', 'openai_model']:
                    # 敏感字段保存到本地文件
                    sensitive_fields[key] = value
                elif hasattr(config, key):
                    # 普通字段保存到数据库
                    normal_fields[key] = value
            
            # 保存敏感字段到本地文件
            if sensitive_fields:
                local_config_storage.save_ai_config(
                    user_id,
                    api_key=sensitive_fields.get('openai_api_key'),
                    base_url=sensitive_fields.get('openai_base_url'),
                    model=sensitive_fields.get('openai_model')
                )
                logger.info(f"用户 {user_id} 的敏感配置已保存到本地文件")
            
            # 更新数据库中的普通字段
            if normal_fields:
                for key, value in normal_fields.items():
                    setattr(config, key, value)
                
                await db.commit()
                await db.refresh(config)
                logger.info(f"用户 {user_id} 的数据库配置已更新")
            
            # 加载本地配置并合并到返回对象
            local_config = local_config_storage.load_ai_config(user_id)
            if local_config:
                config.openai_api_key = local_config.get('api_key')
                config.openai_base_url = local_config.get('base_url')
                config.openai_model = local_config.get('model')
            
            return config
            
        except Exception as e:
            await db.rollback()
            logger.error(f"更新用户配置失败: {user_id} - {str(e)}")
            raise
    
    async def get_or_create_user_config(
        self, 
        db: AsyncSession, 
        user_id: uuid.UUID
    ) -> UserConfig:
        """获取或创建用户配置
        
        如果配置不存在，自动创建一个新的配置
        同时从本地文件加载敏感配置
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            
        Returns:
            用户配置对象（包含本地文件中的敏感配置）
        """
        config = await self.get_user_config(db, user_id)
        if not config:
            config = await self.create_user_config(db, user_id)
        
        # 加载本地配置
        local_config = local_config_storage.load_ai_config(user_id)
        if local_config:
            config.openai_api_key = local_config.get('api_key')
            config.openai_base_url = local_config.get('base_url')
            config.openai_model = local_config.get('model')
        
        return config
    
    async def clear_ai_config(
        self,
        db: AsyncSession,
        user_id: uuid.UUID
    ) -> UserConfig:
        """清除用户的 AI 配置
        
        删除本地文件中的敏感配置
        
        Args:
            db: 数据库会话
            user_id: 用户ID
            
        Returns:
            更新后的配置对象
        """
        try:
            # 删除本地配置文件
            local_config_storage.delete_ai_config(user_id)
            logger.info(f"用户 {user_id} 的本地AI配置已清除")
            
            # 返回数据库配置
            config = await self.get_or_create_user_config(db, user_id)
            return config
            
        except Exception as e:
            logger.error(f"清除AI配置失败: {user_id} - {str(e)}")
            raise


# 全局用户配置服务实例
user_config_service = UserConfigService()

