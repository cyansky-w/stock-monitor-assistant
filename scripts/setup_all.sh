#!/bin/bash
# 股票智能盯盘助手 - 一键初始化所有环境

echo "============================================"
echo "股票智能盯盘助手 - 环境初始化"
echo "============================================"
echo ""

ROOT_DIR="$(dirname "$0")/.."

# ============ 后端初始化 ============
echo "[1/3] 初始化后端环境..."
cd "$ROOT_DIR/backend" || exit

if [ ! -d "venv" ]; then
    echo "  - 创建 Python 虚拟环境..."
    python3 -m venv venv
fi

echo "  - 激活虚拟环境..."
source venv/bin/activate

echo "  - 安装后端依赖..."
pip install -r requirements.txt

echo "  - 后端环境初始化完成!"
echo ""

# ============ Flutter 前端初始化 ============
echo "[2/3] 初始化 Flutter 前端..."
cd "$ROOT_DIR/frontend" || exit

echo "  - 检查 Flutter 环境..."
flutter doctor

echo "  - 获取 Flutter 依赖..."
flutter pub get

echo "  - Flutter 前端初始化完成!"
echo ""

# ============ React 管理后台初始化 ============
echo "[3/3] 初始化 React 管理后台..."
cd "$ROOT_DIR/admin-web" || exit

echo "  - 安装 npm 依赖..."
npm install

echo "  - React 管理后台初始化完成!"
echo ""

# ============ 完成 ============
cd "$ROOT_DIR" || exit

echo "============================================"
echo "环境初始化完成! 🎉"
echo "============================================"
echo ""
echo "下一步:"
echo "  1. 启动后端:        ./scripts/start_backend.sh"
echo "  2. 启动 Flutter:    ./scripts/start_flutter.sh"
echo "  3. 启动管理后台:    ./scripts/start_admin.sh"
echo ""
echo "或使用 Docker:"
echo "  docker-compose up -d"
echo ""

# 设置脚本执行权限
chmod +x "$ROOT_DIR/scripts"/*.sh

echo "已自动设置脚本执行权限"
echo ""

