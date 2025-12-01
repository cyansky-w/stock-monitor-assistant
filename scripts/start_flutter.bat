@echo off
REM 股票智能盯盘助手 - Flutter 前端启动脚本 (Windows)
echo ========================================
echo 股票智能盯盘助手 - Flutter 前端启动
echo ========================================
echo.

cd /d "%~dp0\..\frontend"

echo [1/3] 检查 Flutter 环境...
flutter doctor -v

echo.
echo [2/3] 获取依赖...
flutter pub get

echo.
echo [3/3] 启动 Windows 桌面版...
echo.
echo ----------------------------------------
echo 正在启动应用，请稍候...
echo ----------------------------------------
echo.

flutter run -d windows

