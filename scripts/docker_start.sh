#!/bin/bash
# 股票智能盯盘助手 - Docker 快速启动脚本 (macOS/Linux)

echo "============================================"
echo "股票智能盯盘助手 - Docker 启动"
echo "============================================"
echo ""

cd "$(dirname "$0")/.." || exit

# 检查 Docker 是否运行
if ! docker info > /dev/null 2>&1; then
    echo "[错误] Docker 未运行，请先启动 Docker"
    echo ""
    exit 1
fi

echo "[1/3] 检查 Docker 环境..."
docker --version
docker-compose --version
echo ""

echo "[2/3] 启动所有服务..."
docker-compose up -d
echo ""

echo "[3/3] 等待服务启动..."
sleep 5

echo ""
echo "============================================"
echo "服务启动完成! 🎉"
echo "============================================"
echo ""
echo "访问地址:"
echo "  - 后端 API:    http://localhost:8000"
echo "  - API 文档:    http://localhost:8000/docs"
echo "  - PostgreSQL:  localhost:5432"
echo "  - Redis:       localhost:6250"
echo "  - pgAdmin:     http://localhost:5050"
echo ""
echo "常用命令:"
echo "  - 查看日志:    docker-compose logs -f backend"
echo "  - 停止服务:    docker-compose down"
echo "  - 重启服务:    docker-compose restart"
echo ""
echo "创建管理员账号:"
echo "  docker-compose exec backend python scripts/create_admin.py"
echo ""

