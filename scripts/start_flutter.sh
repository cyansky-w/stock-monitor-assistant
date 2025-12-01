#!/bin/bash
# 股票智能盯盘助手 - Flutter 前端启动脚本 (macOS/Linux)

echo "========================================"
echo "股票智能盯盘助手 - Flutter 前端启动"
echo "========================================"
echo ""

cd "$(dirname "$0")/../frontend" || exit

echo "[1/3] 检查 Flutter 环境..."
flutter doctor -v

echo ""
echo "[2/3] 获取依赖..."
flutter pub get

echo ""
echo "[3/3] 启动应用..."
echo ""
echo "----------------------------------------"
echo "可用设备列表:"
echo "----------------------------------------"
flutter devices

echo ""
echo "请选择启动方式:"
echo "1) macOS 桌面版"
echo "2) Chrome 浏览器"
echo "3) Android 模拟器"
read -p "请输入选项 (1-3): " choice

case $choice in
    1)
        echo "启动 macOS 桌面版..."
        flutter run -d macos
        ;;
    2)
        echo "启动 Chrome 浏览器版..."
        flutter run -d chrome
        ;;
    3)
        echo "启动 Android 版..."
        flutter run -d android
        ;;
    *)
        echo "无效选项，使用默认设备..."
        flutter run
        ;;
esac

