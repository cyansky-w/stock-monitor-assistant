@echo off
REM 股票智能盯盘助手 - React 管理后台启动脚本 (Windows)
echo ========================================
echo 股票智能盯盘助手 - React 管理后台启动
echo ========================================
echo.

cd /d "%~dp0\..\admin-web"

REM 检查 node_modules 是否存在
if not exist "node_modules" (
    echo [1/2] 安装依赖...
    npm install
) else (
    echo [1/2] 依赖已安装
)

echo [2/2] 启动开发服务器...
echo.
echo ----------------------------------------
echo 服务地址: http://localhost:5173
echo ----------------------------------------
echo.
echo 按 Ctrl+C 停止服务
echo.

npm run dev

