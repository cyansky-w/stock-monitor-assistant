"""创建管理员账号

使用场景：
- 创建第一个超级管理员账号
- 可以指定邮箱和密码，或使用默认值

运行方法：
cd backend
python -m scripts.create_admin

或指定邮箱和密码：
python -m scripts.create_admin --email admin@example.com --password your_password
"""

import asyncio
import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.user import User
from app.models.user_config import UserConfig
from app.models.database import async_session_maker
from app.services.user_manager import UserManager, get_user_manager
from sqlalchemy import select
from fastapi_users.password import PasswordHelper


async def create_admin_user(email: str, password: str):
    """创建管理员用户"""
    print(f"开始创建管理员账号: {email}")
    
    async with async_session_maker() as session:
        # 检查用户是否已存在
        result = await session.execute(
            select(User).where(User.email == email)
        )
        existing_user = result.scalar_one_or_none()
        
        if existing_user:
            # 如果用户存在，更新为超级用户
            if existing_user.is_superuser:
                print(f"❌ 用户 {email} 已经是超级管理员")
                return False
            else:
                existing_user.is_superuser = True
                existing_user.role = "ADMIN"
                await session.commit()
                print(f"✅ 用户 {email} 已升级为超级管理员")
                return True
        
        # 创建新用户
        password_helper = PasswordHelper()
        hashed_password = password_helper.hash(password)
        
        new_user = User(
            email=email,
            hashed_password=hashed_password,
            is_active=True,
            is_superuser=True,
            is_verified=True,
            role="ADMIN",
            username="admin"
        )
        
        session.add(new_user)
        await session.flush()  # 获取 user.id
        
        # 创建用户配置
        config = UserConfig(user_id=new_user.id)
        session.add(config)
        
        await session.commit()
        
        print(f"✅ 管理员账号创建成功！")
        print(f"   邮箱: {email}")
        print(f"   密码: {password}")
        print(f"   角色: ADMIN")
        print(f"   超级用户: True")
        
        return True


def main():
    parser = argparse.ArgumentParser(description='创建管理员账号')
    parser.add_argument(
        '--email',
        default='admin@stockmonitor.com',
        help='管理员邮箱 (默认: admin@stockmonitor.com)'
    )
    parser.add_argument(
        '--password',
        default='admin123456',
        help='管理员密码 (默认: admin123456)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("股票智能盯盘助手 - 创建管理员账号")
    print("=" * 60)
    
    success = asyncio.run(create_admin_user(args.email, args.password))
    
    if success:
        print("\n⚠️  请妥善保管管理员账号信息！")
        print("⚠️  建议首次登录后立即修改密码！")
    
    print("=" * 60)


if __name__ == "__main__":
    main()

