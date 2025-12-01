"""添加用户AI配置字段的数据库迁移脚本

支持 SQLite (本地) 和 PostgreSQL (Docker)

使用方法：
    # 本地环境 (SQLite)
    python -m backend.scripts.add_ai_config_fields
    
    # Docker 环境 (PostgreSQL)
    docker exec -it stock-monitor-backend python scripts/add_ai_config_fields.py
"""
import asyncio
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sqlalchemy import text
from app.models.database import async_session_maker
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def detect_database_type(session):
    """检测数据库类型"""
    try:
        # 尝试 PostgreSQL 查询
        result = await session.execute(text("SELECT version()"))
        version = result.scalar()
        if 'PostgreSQL' in version:
            return "postgresql"
    except:
        pass
    
    try:
        # 尝试 SQLite 查询
        await session.execute(text("SELECT sqlite_version()"))
        return "sqlite"
    except:
        pass
    
    return "unknown"


async def add_ai_config_fields():
    """添加AI配置字段到user_configs表"""
    
    async with async_session_maker() as session:
        try:
            # 检测数据库类型
            db_type = await detect_database_type(session)
            logger.info(f"📊 检测到数据库类型: {db_type.upper()}")
            
            if db_type == "unknown":
                logger.error("❌ 未知的数据库类型")
                return
            
            # 检查表是否存在
            if db_type == "postgresql":
                result = await session.execute(
                    text("""
                        SELECT EXISTS (
                            SELECT FROM information_schema.tables 
                            WHERE table_name = 'user_configs'
                        )
                    """)
                )
                table_exists = result.scalar()
            else:  # sqlite
                result = await session.execute(
                    text("SELECT name FROM sqlite_master WHERE type='table' AND name='user_configs'")
                )
                table_exists = result.scalar_one_or_none() is not None
            
            if not table_exists:
                logger.warning("⚠️ user_configs 表不存在，跳过迁移")
                logger.info("提示: 请先启动应用让数据库表自动创建")
                return
            
            # 获取现有列
            if db_type == "postgresql":
                result = await session.execute(
                    text("""
                        SELECT column_name 
                        FROM information_schema.columns 
                        WHERE table_name = 'user_configs'
                    """)
                )
                columns = [row[0] for row in result.fetchall()]
            else:  # sqlite
                result = await session.execute(
                    text("PRAGMA table_info(user_configs)")
                )
                columns = [row[1] for row in result.fetchall()]
            
            logger.info(f"现有字段: {', '.join(columns)}")
            
            # 准备要添加的字段
            fields_to_add = []
            if 'openai_api_key' not in columns:
                fields_to_add.append(
                    "ALTER TABLE user_configs ADD COLUMN openai_api_key VARCHAR(255)"
                )
            if 'openai_base_url' not in columns:
                fields_to_add.append(
                    "ALTER TABLE user_configs ADD COLUMN openai_base_url VARCHAR(255)"
                )
            if 'openai_model' not in columns:
                fields_to_add.append(
                    "ALTER TABLE user_configs ADD COLUMN openai_model VARCHAR(50)"
                )
            
            if not fields_to_add:
                logger.info("✅ 所有AI配置字段已存在，无需迁移")
                return
            
            # 执行迁移
            logger.info(f"准备添加 {len(fields_to_add)} 个字段...")
            for sql in fields_to_add:
                logger.info(f"执行SQL: {sql}")
                await session.execute(text(sql))
            
            await session.commit()
            logger.info("✅ 数据库迁移成功！已添加AI配置字段")
            logger.info(f"新增字段: openai_api_key, openai_base_url, openai_model")
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ 数据库迁移失败: {str(e)}")
            raise


async def main():
    """主函数"""
    logger.info("开始数据库迁移...")
    await add_ai_config_fields()
    logger.info("迁移完成！")


if __name__ == "__main__":
    asyncio.run(main())

