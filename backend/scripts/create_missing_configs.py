"""为现有用户创建缺失的配置记录

使用场景：
- 如果在修复前已经注册了用户
- 这些用户可能没有 user_configs 记录
- 运行此脚本为他们补充配置

运行方法：
cd backend
python -m scripts.create_missing_configs
"""

import asyncio
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.user import User
from app.models.user_config import UserConfig
from app.models.database import async_session_maker
from sqlalchemy import select


async def create_missing_configs():
    """为没有配置的用户创建配置"""
    print("开始检查用户配置...")
    
    async with async_session_maker() as session:
        # 查找所有用户
        result = await session.execute(select(User))
        users = result.scalars().all()
        
        total_users = len(users)
        print(f"找到 {total_users} 个用户")
        
        if total_users == 0:
            print("没有用户需要处理")
            return
        
        created_count = 0
        skipped_count = 0
        
        for user in users:
            # 检查是否已有配置
            config_result = await session.execute(
                select(UserConfig).where(UserConfig.user_id == user.id)
            )
            existing_config = config_result.scalar_one_or_none()
            
            if not existing_config:
                # 创建配置
                config = UserConfig(user_id=user.id)
                session.add(config)
                created_count += 1
                print(f"✅ 为用户 {user.email} (ID: {user.id}) 创建配置")
            else:
                skipped_count += 1
                print(f"⏭️  用户 {user.email} (ID: {user.id}) 已有配置，跳过")
        
        # 提交所有更改
        if created_count > 0:
            await session.commit()
            print(f"\n✅ 成功为 {created_count} 个用户创建了配置")
        
        print(f"📊 统计：")
        print(f"  - 总用户数: {total_users}")
        print(f"  - 创建配置: {created_count}")
        print(f"  - 已有配置: {skipped_count}")


async def verify_configs():
    """验证所有用户都有配置"""
    print("\n开始验证...")
    
    async with async_session_maker() as session:
        # 查找所有用户
        result = await session.execute(select(User))
        users = result.scalars().all()
        
        missing = []
        for user in users:
            config_result = await session.execute(
                select(UserConfig).where(UserConfig.user_id == user.id)
            )
            if not config_result.scalar_one_or_none():
                missing.append(user.email)
        
        if missing:
            print(f"❌ 以下 {len(missing)} 个用户仍然缺少配置：")
            for email in missing:
                print(f"  - {email}")
            return False
        else:
            print(f"✅ 验证通过！所有 {len(users)} 个用户都有配置")
            return True


async def main():
    """主函数"""
    print("=" * 60)
    print("用户配置修复脚本")
    print("=" * 60)
    print()
    
    try:
        # 创建缺失的配置
        await create_missing_configs()
        
        # 验证结果
        success = await verify_configs()
        
        print()
        print("=" * 60)
        if success:
            print("✅ 修复完成！")
        else:
            print("❌ 修复失败，请检查日志")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())

