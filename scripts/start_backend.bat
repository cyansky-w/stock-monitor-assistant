@echo off
REM 股票智能盯盘助手 - 后端启动脚本 (Windows)
echo ========================================
echo 股票智能盯盘助手 - 后端服务启动
echo ========================================
echo.

cd /d "%~dp0\..\backend"

REM 检查虚拟环境是否存在
if not exist "venv" (
    echo [1/4] 创建 Python 虚拟环境...
    python -m venv venv
) else (
    echo [1/4] 虚拟环境已存在
)

echo [2/4] 激活虚拟环境...
call venv\Scripts\activate.bat

echo [3/4] 安装/更新依赖...
pip install -r requirements.txt -q

echo [4/4] 启动后端服务...
echo.
echo ----------------------------------------
echo 服务地址: http://localhost:8000
echo API文档: http://localhost:8000/docs
echo ----------------------------------------
echo.
echo 按 Ctrl+C 停止服务
echo.

uvicorn main:app --reload --host 0.0.0.0 --port 8000

