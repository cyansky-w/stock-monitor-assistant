@echo off
REM 股票智能盯盘助手 - 一键初始化所有环境
echo ============================================
echo 股票智能盯盘助手 - 环境初始化
echo ============================================
echo.

set ROOT_DIR=%~dp0..

REM ============ 后端初始化 ============
echo [1/3] 初始化后端环境...
cd /d "%ROOT_DIR%\backend"

if not exist "venv" (
    echo   - 创建 Python 虚拟环境...
    python -m venv venv
)

echo   - 激活虚拟环境...
call venv\Scripts\activate.bat

echo   - 安装后端依赖...
pip install -r requirements.txt

echo   - 后端环境初始化完成!
echo.

REM ============ Flutter 前端初始化 ============
echo [2/3] 初始化 Flutter 前端...
cd /d "%ROOT_DIR%\frontend"

echo   - 检查 Flutter 环境...
flutter doctor

echo   - 获取 Flutter 依赖...
flutter pub get

echo   - Flutter 前端初始化完成!
echo.

REM ============ React 管理后台初始化 ============
echo [3/3] 初始化 React 管理后台...
cd /d "%ROOT_DIR%\admin-web"

echo   - 安装 npm 依赖...
npm install

echo   - React 管理后台初始化完成!
echo.

REM ============ 完成 ============
cd /d "%ROOT_DIR%"

echo ============================================
echo 环境初始化完成! 🎉
echo ============================================
echo.
echo 下一步:
echo   1. 启动后端:        scripts\start_backend.bat
echo   2. 启动 Flutter:    scripts\start_flutter.bat
echo   3. 启动管理后台:    scripts\start_admin.bat
echo.
echo 或使用 Docker:
echo   docker-compose up -d
echo.
pause

