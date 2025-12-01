@echo off
REM Docker 环境用户配置功能部署脚本
REM 适用于 Windows 环境

echo ========================================
echo  用户配置功能 - Docker 环境部署
echo ========================================
echo.

echo [1/5] 检查 Docker 环境...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误: 未检测到 Docker，请先安装 Docker Desktop
    pause
    exit /b 1
)
echo ✅ Docker 已安装

echo.
echo [2/5] 创建本地配置目录...
if not exist "user_configs" (
    mkdir user_configs
    echo ✅ 创建目录: user_configs
) else (
    echo ✅ 目录已存在: user_configs
)

echo.
echo [3/5] 重建并启动 Docker 容器...
docker-compose down
docker-compose up -d --build
timeout /t 10 /nobreak >nul

echo.
echo [4/5] 等待服务启动...
:wait_loop
docker exec stock-monitor-backend python -c "print('ok')" >nul 2>&1
if errorlevel 1 (
    echo    等待后端服务启动...
    timeout /t 2 /nobreak >nul
    goto wait_loop
)
echo ✅ 后端服务已启动

echo.
echo [5/5] 运行数据库迁移...
docker exec -it stock-monitor-backend python scripts/add_ai_config_fields.py

echo.
echo ========================================
echo  部署完成！
echo ========================================
echo.
echo 📝 下一步操作：
echo.
echo 1. 访问 API 文档: http://localhost:8000/docs
echo 2. 访问管理后台: http://localhost:5173
echo 3. 检查配置目录: dir user_configs
echo.
echo 📖 详细文档：
echo    - DOCKER_USER_CONFIG_GUIDE.md
echo    - USER_AI_CONFIG_GUIDE.md
echo.
echo ⚠️  重要提示：
echo    请修改 docker-compose.yml 中的 CONFIG_ENCRYPTION_KEY
echo    使用强加密密钥以保护用户数据！
echo.
pause

