# 股票智能盯盘助手 - 项目启动指南

## 📋 目录

- [环境要求](#环境要求)
- [快速启动（Docker）](#快速启动docker推荐)
- [手动启动](#手动启动)
- [验证启动](#验证启动)
- [常见问题](#常见问题)
- [开发工具推荐](#开发工具推荐)

---

## 🔧 环境要求

### **必需环境**

| 组件 | 版本要求 | 用途 |
|------|---------|------|
| **Python** | 3.11+ | 后端服务 |
| **Flutter** | 3.16+ | 移动/桌面前端 |
| **Node.js** | 18+ | React 管理后台 |
| **PostgreSQL** | 15+ | 数据库（生产环境） |
| **Docker** | 20.10+ | 容器化部署（推荐） |
| **Docker Compose** | 2.0+ | 多容器编排 |

### **可选环境**

- **Redis** 7+ - 缓存服务（性能优化）
- **SQLite** - 本地开发数据库（开发环境）

### **操作系统支持**

- ✅ Windows 10/11
- ✅ macOS 12+
- ✅ Linux (Ubuntu 20.04+)

---

## 🚀 快速启动（Docker 推荐）

### **前提条件**

确保已安装 Docker 和 Docker Compose：

```bash
# 检查 Docker 版本
docker --version
# Docker version 24.0.0 或更高

# 检查 Docker Compose 版本
docker-compose --version
# Docker Compose version v2.20.0 或更高
```

### **一键启动所有服务**

```bash
# 1. 克隆项目（如果还没有）
git clone <repository_url>
cd stock-monitor-assistant

# 2. 启动所有服务
docker-compose up -d

# 3. 查看服务状态
docker-compose ps
```

### **服务访问地址**

| 服务 | 地址 | 说明 |
|------|------|------|
| **后端 API** | http://localhost:8000 | FastAPI 服务 |
| **API 文档** | http://localhost:8000/docs | Swagger UI |
| **PostgreSQL** | localhost:5432 | 数据库 |
| **Redis** | localhost:6250 | 缓存服务 |
| **pgAdmin** | http://localhost:5050 | 数据库管理工具 |

### **Docker 常用命令**

```bash
# 查看日志
docker-compose logs -f backend

# 停止所有服务
docker-compose down

# 重启服务
docker-compose restart backend

# 进入容器
docker-compose exec backend bash

# 查看资源占用
docker stats
```

---

## 📦 手动启动

如果不使用 Docker，可以按以下步骤手动启动各个服务。

### **第一步：启动后端服务**

#### 1.1 安装 Python 依赖

```bash
cd backend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

#### 1.2 配置数据库

**方式一：使用 SQLite（开发环境）**

后端默认配置已使用 SQLite，无需额外配置。

**方式二：使用 PostgreSQL（生产环境）**

```bash
# 安装 PostgreSQL（如果未安装）
# Windows: 从官网下载安装包
# macOS: brew install postgresql@15
# Linux: sudo apt install postgresql-15

# 创建数据库
psql -U postgres
CREATE DATABASE stock_monitor;
CREATE USER admin WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE stock_monitor TO admin;
\q
```

修改 `backend/.env` 文件（如果不存在，从 `.env.example` 复制）：

```env
DATABASE_URL=postgresql+asyncpg://admin:your_password@localhost:5432/stock_monitor
SECRET_KEY=your-secret-key-change-in-production
LOG_LEVEL=INFO
```

#### 1.3 启动后端服务

```bash
# 确保在 backend 目录下
cd backend

# 启动服务
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

**输出示例**：
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     正在初始化数据库...
INFO:     数据库初始化完成
INFO:     Application startup complete.
```

#### 1.4 创建管理员账号

```bash
# 打开新终端，进入 backend 目录
cd backend

# 激活虚拟环境
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate     # Windows

# 创建超级管理员
python scripts/create_admin.py
```

按提示输入邮箱和密码，例如：
- 邮箱：`admin@stockmonitor.com`
- 密码：`admin123456`

---

### **第二步：启动 Flutter 前端（Windows 桌面版）**

#### 2.1 安装 Flutter

**Windows**:
1. 下载 Flutter SDK: https://flutter.dev/docs/get-started/install/windows
2. 解压到 `C:\src\flutter`
3. 添加到环境变量 PATH: `C:\src\flutter\bin`

**macOS**:
```bash
# 使用 Homebrew
brew install flutter
```

**验证安装**:
```bash
flutter doctor
```

#### 2.2 配置 Flutter

```bash
cd frontend

# 获取依赖
flutter pub get

# 检查 Windows 桌面支持
flutter doctor
```

#### 2.3 配置后端地址

修改 `frontend/lib/services/api_client.dart`：

```dart
ApiClient({String baseUrl = 'http://localhost:8000'}) {
  // 如果后端在其他地址，修改这里
}
```

#### 2.4 启动 Flutter 应用

```bash
# Windows 桌面版
flutter run -d windows

# 或者选择设备
flutter devices
flutter run -d <device_id>
```

**可用平台**：
- `windows` - Windows 桌面
- `chrome` - Web 浏览器（开发调试）
- `android` - Android 设备（需要模拟器或真机）

---

### **第三步：启动 React 管理后台（可选）**

#### 3.1 安装 Node.js 依赖

```bash
cd admin-web

# 安装依赖
npm install
```

#### 3.2 配置代理（开发环境）

修改 `admin-web/vite.config.ts`：

```typescript
export default defineConfig({
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  }
})
```

#### 3.3 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

---

## ✅ 验证启动

### **1. 后端验证**

**访问 API 文档**：
```
http://localhost:8000/docs
```

**健康检查**：
```bash
curl http://localhost:8000/health
# 响应: {"status": "healthy"}
```

**测试注册接口**：
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "test123456"}'
```

### **2. Flutter 前端验证**

1. 启动应用后，应该看到登录页面
2. 尝试登录（使用刚创建的管理员账号）
3. 登录成功后应该：
   - ✅ 显示绿色 Toast："登录成功！"
   - ✅ 自动跳转到首页

### **3. React 管理后台验证**

1. 访问 http://localhost:5173
2. 使用管理员账号登录
3. 应该能看到用户列表页面

---

## 🐛 常见问题

### **问题1：后端启动失败 - 端口被占用**

**错误信息**：
```
ERROR: [Errno 48] Address already in use
```

**解决方案**：

**Windows**:
```powershell
# 查找占用 8000 端口的进程
netstat -ano | findstr :8000

# 结束进程（替换 <PID> 为实际进程ID）
taskkill /PID <PID> /F
```

**macOS/Linux**:
```bash
# 查找占用 8000 端口的进程
lsof -i :8000

# 结束进程
kill -9 <PID>
```

---

### **问题2：Flutter 无法连接后端**

**错误提示**：
```
"无法连接到服务器，请检查网络"
```

**解决方案**：

1. **检查后端是否启动**：
```bash
curl http://localhost:8000/health
```

2. **检查防火墙设置**：
   - Windows: 允许 Python 通过防火墙
   - macOS: 系统偏好设置 → 安全性与隐私 → 防火墙

3. **修改 API 地址**：

如果后端不在 localhost，修改 `frontend/lib/services/api_client.dart`：
```dart
ApiClient({String baseUrl = 'http://192.168.1.100:8000'}) {
```

---

### **问题3：Docker 启动失败 - 数据库连接错误**

**错误日志**：
```
sqlalchemy.exc.OperationalError: could not connect to server
```

**解决方案**：

1. **等待数据库完全启动**：
```bash
# 查看数据库日志
docker-compose logs db

# 等待看到 "database system is ready to accept connections"
```

2. **重启后端服务**：
```bash
docker-compose restart backend
```

---

### **问题4：Flutter pub get 失败**

**错误信息**：
```
Git error: Command failed: git
```

**解决方案**：

1. **安装 Git**：
   - Windows: https://git-scm.com/download/win
   - macOS: `brew install git`

2. **清理缓存**：
```bash
flutter clean
flutter pub cache repair
flutter pub get
```

---

### **问题5：npm install 失败**

**错误信息**：
```
ERESOLVE unable to resolve dependency tree
```

**解决方案**：

```bash
# 清理缓存
npm cache clean --force

# 删除 node_modules
rm -rf node_modules package-lock.json

# 重新安装
npm install --legacy-peer-deps
```

---

### **问题6：数据库表不存在**

**错误信息**：
```
relation "user" does not exist
```

**解决方案**：

后端会在启动时自动创建表，如果没有创建：

```bash
# 进入 Python 环境
cd backend
python

# 手动创建表
>>> from app.models import create_db_and_tables
>>> import asyncio
>>> asyncio.run(create_db_and_tables())
>>> exit()
```

---

## 🛠️ 开发工具推荐

### **后端开发**

| 工具 | 用途 | 下载地址 |
|------|------|---------|
| **PyCharm** | Python IDE | https://www.jetbrains.com/pycharm/ |
| **VS Code** | 轻量编辑器 | https://code.visualstudio.com/ |
| **Postman** | API 测试 | https://www.postman.com/ |
| **pgAdmin** | 数据库管理 | https://www.pgadmin.org/ |

**VS Code 推荐插件**：
- Python
- Pylance
- autoDocstring
- GitLens

---

### **Flutter 开发**

| 工具 | 用途 | 下载地址 |
|------|------|---------|
| **Android Studio** | Flutter IDE | https://developer.android.com/studio |
| **VS Code** | 轻量编辑器 | https://code.visualstudio.com/ |

**VS Code 推荐插件**：
- Flutter
- Dart
- Flutter Widget Snippets
- Awesome Flutter Snippets

---

### **React 开发**

| 工具 | 用途 |
|------|------|
| **VS Code** | 推荐编辑器 |
| **React Developer Tools** | Chrome 扩展 |

**VS Code 推荐插件**：
- ES7+ React/Redux/React-Native snippets
- Prettier - Code formatter
- ESLint
- Auto Import

---

## 📚 下一步

启动成功后，可以：

1. **阅读开发文档**：
   - [项目规划](PROJECT_PLAN.md) - 了解项目功能和架构
   - [开发规则](DEV_RULES.md) - 代码规范和约束
   - [错误处理测试指南](ERROR_HANDLING_TEST_GUIDE.md) - 测试错误处理

2. **开始开发**：
   - 后端：在 `backend/app/api/` 添加新接口
   - Flutter：在 `frontend/lib/pages/` 添加新页面
   - React：在 `admin-web/src/pages/` 添加新页面

3. **运行测试**：
```bash
# 后端测试
cd backend
pytest

# Flutter 测试
cd frontend
flutter test
```

---

## 🆘 获取帮助

如果遇到问题：

1. **查看日志**：
   - 后端日志：`docker-compose logs -f backend` 或控制台输出
   - Flutter：查看终端输出
   - React：查看浏览器控制台

2. **查看文档**：
   - [常见问题](#常见问题)
   - [API 文档](http://localhost:8000/docs)
   - [项目规划](PROJECT_PLAN.md)

3. **提交 Issue**：
   - 描述问题和复现步骤
   - 附上错误日志
   - 说明操作系统和版本

---

## 🎉 启动成功！

如果所有服务都正常启动，你应该能看到：

- ✅ 后端 API 文档：http://localhost:8000/docs
- ✅ Flutter 应用窗口打开
- ✅ React 管理后台：http://localhost:5173
- ✅ 可以正常登录和使用

现在可以开始开发了！🚀

---

**最后更新时间**：2025年12月1日  
**维护者**：股票智能盯盘助手开发团队

