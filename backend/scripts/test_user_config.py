"""测试用户配置API的脚本

使用方法：
    python -m backend.scripts.test_user_config
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.models.database import async_session_maker
from app.services.user_config_service import user_config_service
import uuid
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_user_config():
    """测试用户配置服务"""
    
    # 使用一个测试用户ID（实际使用时应该是真实用户ID）
    test_user_id = uuid.uuid4()
    
    async with async_session_maker() as session:
        try:
            logger.info("=" * 60)
            logger.info("测试 1: 创建用户配置")
            logger.info("=" * 60)
            
            config = await user_config_service.create_user_config(session, test_user_id)
            logger.info(f"✅ 创建成功: user_id={config.user_id}")
            logger.info(f"   默认配置: theme={config.theme}, deploy_mode={config.deploy_mode}")
            
            logger.info("\n" + "=" * 60)
            logger.info("测试 2: 更新AI配置")
            logger.info("=" * 60)
            
            updated_config = await user_config_service.update_user_config(
                session,
                test_user_id,
                openai_api_key="sk-test-key-123",
                openai_base_url="https://api.openai.com/v1",
                openai_model="gpt-4"
            )
            logger.info(f"✅ 更新成功:")
            logger.info(f"   API Key: {updated_config.openai_api_key[:20]}...")
            logger.info(f"   Base URL: {updated_config.openai_base_url}")
            logger.info(f"   Model: {updated_config.openai_model}")
            
            logger.info("\n" + "=" * 60)
            logger.info("测试 3: 获取用户配置")
            logger.info("=" * 60)
            
            retrieved_config = await user_config_service.get_user_config(session, test_user_id)
            if retrieved_config:
                logger.info(f"✅ 获取成功:")
                logger.info(f"   User ID: {retrieved_config.user_id}")
                logger.info(f"   API Key: {retrieved_config.openai_api_key[:20]}...")
                logger.info(f"   Base URL: {retrieved_config.openai_base_url}")
                logger.info(f"   Model: {retrieved_config.openai_model}")
            
            logger.info("\n" + "=" * 60)
            logger.info("测试 4: 清除AI配置")
            logger.info("=" * 60)
            
            cleared_config = await user_config_service.update_user_config(
                session,
                test_user_id,
                openai_api_key=None,
                openai_base_url=None,
                openai_model=None
            )
            logger.info(f"✅ 清除成功:")
            logger.info(f"   API Key: {cleared_config.openai_api_key}")
            logger.info(f"   Base URL: {cleared_config.openai_base_url}")
            logger.info(f"   Model: {cleared_config.openai_model}")
            
            logger.info("\n" + "=" * 60)
            logger.info("测试 5: get_or_create（不存在的用户）")
            logger.info("=" * 60)
            
            new_user_id = uuid.uuid4()
            new_config = await user_config_service.get_or_create_user_config(session, new_user_id)
            logger.info(f"✅ 自动创建成功: user_id={new_config.user_id}")
            
            logger.info("\n" + "=" * 60)
            logger.info("✅ 所有测试通过！")
            logger.info("=" * 60)
            
        except Exception as e:
            logger.error(f"❌ 测试失败: {str(e)}", exc_info=True)
            raise


async def main():
    """主函数"""
    logger.info("开始测试用户配置服务...\n")
    await test_user_config()
    logger.info("\n测试完成！")


if __name__ == "__main__":
    asyncio.run(main())

