"""应用配置"""
from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """应用配置类"""
    
    # 数据库配置
    DATABASE_URL: str = "sqlite+aiosqlite:///./stock_monitor.db"
    
    # Redis配置
    REDIS_URL: str = "redis://localhost:6379"
    
    # JWT密钥
    SECRET_KEY: str = "your-secret-key-change-in-production"
    
    # 功能开关（当前版本全部关闭）
    ENABLE_RBAC: bool = False  # 角色权限控制
    ENABLE_LICENSE: bool = False  # License授权
    ENABLE_QUOTA: bool = False  # 配额限制
    ENABLE_SUBSCRIPTION: bool = False  # 订阅付费
    
    # 部署模式
    DEPLOY_MODE: str = "cloud"  # cloud | local | hybrid
    
    # API配置
    API_V1_PREFIX: str = "/api"
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8080",
        "http://localhost:5173",
    ]
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    
    # 用户默认配置
    DEFAULT_USER_ROLE: str = "FREE"
    
    # JWT Token配置
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7天
    
    # AI配置
    OPENAI_API_KEY: str = "sk-your-api-key"  # 从环境变量读取
    OPENAI_BASE_URL: str = "https://api.huiaigc.com/v1"
    OPENAI_MODEL: str = "gpt-5.1-thinking-all"  # 默认主力模型（深度思考+联网）
    AVAILABLE_MODELS: List[str] = [
        "gpt-5.1-thinking-all",  # 深度思考+联网模型
        "gemini-3-pro-preview",
        "gpt-3.5-turbo",
        "gpt-4",
        "claude-3-sonnet",
    ]
    ENABLE_STREAMING: bool = True
    AI_MAX_CONTEXT_MESSAGES: int = 10  # 上下文最多保留的对话轮数
    AI_REQUEST_TIMEOUT: int = 60  # AI请求超时时间（秒）
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# 创建全局配置实例
settings = Settings()

