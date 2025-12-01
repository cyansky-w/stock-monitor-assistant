"""将现有用户升级为管理员

使用场景：
- 先通过前端或API注册一个普通用户
- 然后用此脚本将该用户升级为管理员

运行方法：
cd backend
python -m scripts.make_admin --email user@example.com

或在Docker中：
docker exec -it stock-monitor-backend python -m scripts.make_admin --email user@example.com
"""

import asyncio
import sys
import argparse
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.models.user import User
from app.models.database import async_session_maker
from sqlalchemy import select


async def make_admin(email: str):
    """将用户升级为管理员"""
    print(f"正在查找用户: {email}")
    
    async with async_session_maker() as session:
        # 查找用户
        result = await session.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()
        
        if not user:
            print(f"❌ 用户 {email} 不存在")
            print(f"   请先通过前端注册该用户，或使用其他邮箱")
            return False
        
        if user.is_superuser:
            print(f"✅ 用户 {email} 已经是超级管理员")
            print(f"   ID: {user.id}")
            print(f"   角色: {user.role}")
            return True
        
        # 升级为管理员
        user.is_superuser = True
        user.role = "ADMIN"
        user.is_verified = True
        
        await session.commit()
        
        print(f"✅ 用户已升级为超级管理员！")
        print(f"   ID: {user.id}")
        print(f"   邮箱: {email}")
        print(f"   角色: ADMIN")
        print(f"   超级用户: True")
        
        return True


async def list_users():
    """列出所有用户"""
    print("当前系统用户列表：")
    print("-" * 80)
    
    async with async_session_maker() as session:
        result = await session.execute(select(User))
        users = result.scalars().all()
        
        if not users:
            print("暂无用户")
            return
        
        for user in users:
            status = "超级管理员" if user.is_superuser else "普通用户"
            print(f"📧 {user.email}")
            print(f"   ID: {user.id}")
            print(f"   角色: {user.role}")
            print(f"   状态: {status}")
            print(f"   激活: {user.is_active}")
            print(f"   创建时间: {user.created_at}")
            print("-" * 80)


def main():
    parser = argparse.ArgumentParser(description='管理员用户管理')
    parser.add_argument(
        '--email',
        help='要升级为管理员的用户邮箱'
    )
    parser.add_argument(
        '--list',
        action='store_true',
        help='列出所有用户'
    )
    
    args = parser.parse_args()
    
    print("=" * 80)
    print("股票智能盯盘助手 - 管理员用户管理")
    print("=" * 80)
    print()
    
    if args.list:
        asyncio.run(list_users())
    elif args.email:
        asyncio.run(make_admin(args.email))
    else:
        print("请指定操作:")
        print("  --list           列出所有用户")
        print("  --email <邮箱>   将指定用户升级为管理员")
        print()
        print("示例:")
        print("  python -m scripts.make_admin --list")
        print("  python -m scripts.make_admin --email admin@example.com")
    
    print()
    print("=" * 80)


if __name__ == "__main__":
    main()

