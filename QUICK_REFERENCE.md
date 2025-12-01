# 快速参考卡片

> 常用命令速查表

## 🚀 启动命令

### Docker 方式

```bash
# Windows
scripts\docker_start.bat

# macOS/Linux
./scripts/docker_start.sh

# 或直接使用
docker-compose up -d
```

### 手动启动

| 服务 | Windows | macOS/Linux |
|------|---------|-------------|
| **后端** | `scripts\start_backend.bat` | `./scripts/start_backend.sh` |
| **Flutter** | `scripts\start_flutter.bat` | `./scripts/start_flutter.sh` |
| **管理后台** | `scripts\start_admin.bat` | `./scripts/start_admin.sh` |

### 一键初始化

```bash
# Windows
scripts\setup_all.bat

# macOS/Linux
./scripts/setup_all.sh
```

---

## 🔗 访问地址

| 服务 | 地址 | 说明 |
|------|------|------|
| **后端 API** | http://localhost:8000 | FastAPI 服务 |
| **API 文档** | http://localhost:8000/docs | Swagger UI |
| **管理后台** | http://localhost:5173 | React Admin |
| **pgAdmin** | http://localhost:5050 | 数据库管理 |
| **PostgreSQL** | localhost:5432 | 数据库 |
| **Redis** | localhost:6250 | 缓存 |

---

## 🐳 Docker 命令

```bash
# 启动所有服务
docker-compose up -d

# 停止所有服务
docker-compose down

# 重启服务
docker-compose restart backend

# 查看日志
docker-compose logs -f backend

# 进入容器
docker-compose exec backend bash

# 查看服务状态
docker-compose ps

# 查看资源占用
docker stats
```

---

## 🛠️ 开发命令

### 后端

```bash
cd backend

# 激活虚拟环境
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# 启动服务
uvicorn main:app --reload

# 创建管理员
python scripts/create_admin.py

# 运行测试
pytest

# 代码格式化
black .
```

### Flutter

```bash
cd frontend

# 获取依赖
flutter pub get

# 运行应用
flutter run -d windows   # Windows
flutter run -d macos     # macOS
flutter run -d chrome    # Web

# 查看可用设备
flutter devices

# 运行测试
flutter test

# 代码格式化
dart format .

# 清理缓存
flutter clean
```

### React

```bash
cd admin-web

# 安装依赖
npm install

# 启动开发服务器
npm run dev

# 构建生产版本
npm run build

# 代码检查
npm run lint

# 预览生产构建
npm run preview
```

---

## 📝 数据库操作

### 使用 pgAdmin（推荐）

访问 http://localhost:5050

- 邮箱: `admin@stockmonitor.com`
- 密码: `admin123`

### 使用命令行

```bash
# 连接数据库
docker-compose exec db psql -U admin -d stock_monitor

# 查看表
\dt

# 查看用户
SELECT * FROM "user";

# 退出
\q
```

---

## 🔍 调试技巧

### 后端调试

```bash
# 查看后端日志
docker-compose logs -f backend

# 查看详细日志（包含 SQL）
# 修改 backend/app/config.py
LOG_LEVEL = "DEBUG"
```

### Flutter 调试

```bash
# 启动时查看详细日志
flutter run -v

# 查看网络请求
# ApiClient 已配置 LogInterceptor，会自动打印

# 热重载
r

# 热重启
R

# 退出
q
```

### React 调试

```bash
# 打开浏览器开发者工具
F12

# 查看网络请求
Network 标签

# 查看组件状态
React Developer Tools
```

---

## ⚠️ 常见问题快速解决

### 端口被占用

```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux
lsof -i :8000
kill -9 <PID>
```

### Flutter 连接后端失败

1. 检查后端是否启动: `curl http://localhost:8000/health`
2. 检查防火墙设置
3. 修改 API 地址为本机 IP

### Docker 容器无法启动

```bash
# 查看容器日志
docker-compose logs backend

# 重新构建镜像
docker-compose build --no-cache backend

# 清理所有容器和镜像
docker-compose down -v
```

### npm install 失败

```bash
# 清理缓存
npm cache clean --force
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
```

---

## 📚 文档链接

- [完整启动指南](GETTING_STARTED.md)
- [项目规划](PROJECT_PLAN.md)
- [开发规则](DEV_RULES.md)
- [错误处理测试](ERROR_HANDLING_TEST_GUIDE.md)
- [数据库查看指南](DATABASE_VIEW_GUIDE.md)
- [Docker 配置指南](DOCKER_SETUP_GUIDE.md)

---

## 🎯 第一次使用？

```bash
# 1. 使用 Docker（最简单）
docker-compose up -d
docker-compose exec backend python scripts/create_admin.py

# 2. 访问 API 文档
http://localhost:8000/docs

# 3. 启动 Flutter（可选）
cd frontend
flutter run -d windows

# 4. 开始开发！
```

---

**提示**: 将此页面添加为浏览器书签，方便随时查阅！📌

