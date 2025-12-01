"""本地配置文件存储服务（用于存储敏感数据）

用户的 API Key 等敏感信息存储在本地加密文件中，而不是数据库
"""
import json
import os
from pathlib import Path
from typing import Optional, Dict
from cryptography.fernet import Fernet
import hashlib
import logging
import uuid

logger = logging.getLogger(__name__)

# 本地配置存储目录（Docker 中会挂载到宿主机）
CONFIG_BASE_DIR = Path(os.getenv("USER_CONFIG_DIR", "./user_configs"))


class LocalConfigStorage:
    """本地加密配置存储"""
    
    def __init__(self, secret_key: Optional[str] = None):
        """初始化
        
        Args:
            secret_key: 加密密钥（从环境变量读取）
        """
        self.secret_key = secret_key or os.getenv("CONFIG_ENCRYPTION_KEY", "default-secret-key-change-me")
        self.encryption_key = self._derive_key(self.secret_key)
        self.cipher = Fernet(self.encryption_key)
        
        # 确保配置目录存在
        CONFIG_BASE_DIR.mkdir(parents=True, exist_ok=True)
        logger.info(f"本地配置存储目录: {CONFIG_BASE_DIR.absolute()}")
    
    def _derive_key(self, secret: str) -> bytes:
        """从密钥字符串派生 Fernet 密钥"""
        # 使用 SHA256 生成 32 字节密钥，然后 base64 编码
        hash_digest = hashlib.sha256(secret.encode()).digest()
        # Fernet 需要 base64 编码的 32 字节密钥
        import base64
        return base64.urlsafe_b64encode(hash_digest)
    
    def _get_user_config_file(self, user_id: uuid.UUID) -> Path:
        """获取用户配置文件路径"""
        return CONFIG_BASE_DIR / f"{user_id}.enc"
    
    def save_ai_config(
        self,
        user_id: uuid.UUID,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None
    ) -> None:
        """保存用户的 AI 配置到加密文件
        
        Args:
            user_id: 用户 ID
            api_key: OpenAI API Key
            base_url: OpenAI Base URL
            model: 偏好模型
        """
        try:
            config_file = self._get_user_config_file(user_id)
            
            # 读取现有配置（如果存在）
            existing_config = {}
            if config_file.exists():
                existing_config = self.load_ai_config(user_id) or {}
            
            # 更新配置
            if api_key is not None:
                existing_config['api_key'] = api_key
            if base_url is not None:
                existing_config['base_url'] = base_url
            if model is not None:
                existing_config['model'] = model
            
            # 加密并保存
            config_json = json.dumps(existing_config)
            encrypted_data = self.cipher.encrypt(config_json.encode())
            
            config_file.write_bytes(encrypted_data)
            logger.info(f"用户 {user_id} 的 AI 配置已保存到本地文件")
            
        except Exception as e:
            logger.error(f"保存配置失败: {str(e)}")
            raise
    
    def load_ai_config(self, user_id: uuid.UUID) -> Optional[Dict[str, str]]:
        """从加密文件加载用户的 AI 配置
        
        Args:
            user_id: 用户 ID
            
        Returns:
            配置字典，如果不存在返回 None
        """
        try:
            config_file = self._get_user_config_file(user_id)
            
            if not config_file.exists():
                return None
            
            # 读取并解密
            encrypted_data = config_file.read_bytes()
            decrypted_data = self.cipher.decrypt(encrypted_data)
            config = json.loads(decrypted_data.decode())
            
            return config
            
        except Exception as e:
            logger.error(f"加载配置失败: {str(e)}")
            return None
    
    def delete_ai_config(self, user_id: uuid.UUID) -> bool:
        """删除用户的 AI 配置文件
        
        Args:
            user_id: 用户 ID
            
        Returns:
            是否成功删除
        """
        try:
            config_file = self._get_user_config_file(user_id)
            
            if config_file.exists():
                config_file.unlink()
                logger.info(f"用户 {user_id} 的 AI 配置文件已删除")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"删除配置失败: {str(e)}")
            return False
    
    def config_exists(self, user_id: uuid.UUID) -> bool:
        """检查用户是否有本地配置文件
        
        Args:
            user_id: 用户 ID
            
        Returns:
            是否存在配置
        """
        config_file = self._get_user_config_file(user_id)
        return config_file.exists()


# 全局实例
local_config_storage = LocalConfigStorage()

