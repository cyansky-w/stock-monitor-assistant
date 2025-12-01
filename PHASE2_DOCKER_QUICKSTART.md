# Phase 2 Docker 环境快速启动指南

## 🐳 Docker 环境配置说明

### 环境变量配置

所有 AI 相关的配置已经在 `docker-compose.yml` 中设置好了：

```yaml
environment:
  # 数据库配置
  DATABASE_URL: postgresql+asyncpg://admin:stock_monitor_2025@db:5432/stock_monitor
  REDIS_URL: redis://redis:6379
  SECRET_KEY: your-secret-key-change-in-production-2025
  LOG_LEVEL: INFO
  
  # AI 配置 (Phase 2)
  OPENAI_API_KEY: sk-ttqgHOyFupdKAVFvbl2esUS7pqMIpRUkNhssS5KEupDroKBo
  OPENAI_BASE_URL: https://api.huiaigc.com/v1
  OPENAI_MODEL: gemini-3-pro-preview
  ENABLE_STREAMING: "True"
```

---

## 🚀 快速启动

### Windows 环境

```batch
# 方法 1: 使用启动脚本（推荐）
.\scripts\docker_start.bat

# 方法 2: 手动启动
docker-compose up -d
```

### Linux/Mac 环境

```bash
# 方法 1: 使用启动脚本（推荐）
./scripts/docker_start.sh

# 方法 2: 手动启动
docker-compose up -d
```

---

## 📊 服务访问地址

启动成功后，可以访问以下服务：

| 服务 | 地址 | 说明 |
|------|------|------|
| 后端 API | http://localhost:8000 | FastAPI 服务 |
| API 文档 | http://localhost:8000/docs | Swagger UI |
| API 文档 (备用) | http://localhost:8000/redoc | ReDoc |
| PostgreSQL | localhost:5432 | 数据库 |
| Redis | localhost:6250 | 缓存服务 |
| pgAdmin | http://localhost:5050 | 数据库管理工具 |

### pgAdmin 登录信息
- 邮箱: `admin@stockmonitor.com`
- 密码: `admin123`

---

## 🔍 查看服务状态

```bash
# 查看所有服务状态
docker-compose ps

# 查看后端日志（实时）
docker-compose logs -f backend

# 查看所有日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f db        # 数据库
docker-compose logs -f redis     # Redis
docker-compose logs -f pgadmin   # pgAdmin
```

---

## 🛠️ 常用命令

### 重启服务
```bash
# 重启所有服务
docker-compose restart

# 重启后端服务
docker-compose restart backend

# 重建并重启后端（代码更新后）
docker-compose up -d --build backend
```

### 停止服务
```bash
# 停止所有服务（保留数据）
docker-compose stop

# 停止并删除容器（保留数据卷）
docker-compose down

# 停止并删除容器和数据卷（清空所有数据）
docker-compose down -v
```

### 进入容器
```bash
# 进入后端容器
docker-compose exec backend bash

# 进入数据库容器
docker-compose exec db psql -U admin -d stock_monitor

# 进入 Redis 容器
docker-compose exec redis redis-cli
```

---

## 🗄️ 数据库管理

### 使用 pgAdmin

1. 访问 http://localhost:5050
2. 登录（邮箱: admin@stockmonitor.com, 密码: admin123）
3. 添加服务器：
   - 名称: Stock Monitor DB
   - 主机: db
   - 端口: 5432
   - 数据库: stock_monitor
   - 用户名: admin
   - 密码: stock_monitor_2025

### 使用命令行

```bash
# 进入数据库
docker-compose exec db psql -U admin -d stock_monitor

# 查看所有表
\dt

# 查看 AI 对话记录
SELECT * FROM ai_conversations LIMIT 10;

# 查看用户表
SELECT * FROM "user" LIMIT 10;

# 退出
\q
```

---

## 🧪 测试 AI 功能

### 1. 检查后端是否正常运行

```bash
# 健康检查
curl http://localhost:8000/health

# 查看 API 文档
# 浏览器访问: http://localhost:8000/docs
```

### 2. 测试 AI 对话（需要先登录获取 token）

**注册用户**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "test123456"
  }'
```

**登录获取 token**
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=test123456"
```

**测试 AI 对话**
```bash
# 将 YOUR_TOKEN 替换为上一步获取的 access_token
curl -X POST http://localhost:8000/api/ai/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "message": "什么是K线图？"
  }'
```

**获取可用模型列表**
```bash
curl -X GET http://localhost:8000/api/ai/models \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 📱 前端连接配置

### Flutter APP

确保 `frontend/lib/services/api_client.dart` 中的 baseUrl 配置正确：

```dart
final apiClientProvider = Provider<ApiClient>((ref) {
  return ApiClient(baseUrl: 'http://localhost:8000');
});
```

**注意**: 
- Windows 桌面端使用 `http://localhost:8000`
- Android 模拟器使用 `http://10.0.2.2:8000`
- Android 真机使用 `http://YOUR_COMPUTER_IP:8000`

### 管理后台 (Admin-Web)

确保 `admin-web/src/api/client.ts` 中的 baseURL 配置正确：

```typescript
const client = axios.create({
  baseURL: 'http://localhost:8000',
  // ...
});
```

---

## 🐛 常见问题

### 1. 端口被占用

**错误**: `Error: Port 8000 is already in use`

**解决方案**:
```bash
# Windows - 查找占用端口的进程
netstat -ano | findstr :8000

# 杀死进程（替换 PID）
taskkill /PID <进程ID> /F

# 或修改 docker-compose.yml 中的端口映射
ports:
  - "8001:8000"  # 改用 8001
```

### 2. 数据库连接失败

**错误**: `could not connect to database`

**解决方案**:
```bash
# 检查数据库容器状态
docker-compose ps db

# 查看数据库日志
docker-compose logs db

# 重启数据库
docker-compose restart db

# 等待健康检查通过
docker-compose ps
```

### 3. AI 接口调用失败

**错误**: `AI服务调用失败`

**可能原因和解决方案**:
1. API Key 错误 - 检查 docker-compose.yml 中的 `OPENAI_API_KEY`
2. 网络问题 - 检查容器能否访问外网：
   ```bash
   docker-compose exec backend curl https://api.huiaigc.com
   ```
3. 模型名称错误 - 确认 `OPENAI_MODEL` 配置正确

### 4. 后端代码修改后不生效

**解决方案**:
```bash
# 重建并重启后端容器
docker-compose up -d --build backend

# 查看是否有错误
docker-compose logs -f backend
```

### 5. 数据丢失

**原因**: 使用了 `docker-compose down -v` 删除了数据卷

**预防**:
- 仅使用 `docker-compose down`（保留数据）
- 或使用 `docker-compose stop`（保留所有内容）

**数据备份**:
```bash
# 备份数据库
docker-compose exec db pg_dump -U admin stock_monitor > backup.sql

# 恢复数据库
cat backup.sql | docker-compose exec -T db psql -U admin -d stock_monitor
```

---

## 📈 性能监控

### 查看容器资源使用

```bash
# 实时监控
docker stats

# 只看特定容器
docker stats stock-monitor-backend
```

### 查看日志大小

```bash
# 清理日志
docker-compose down
docker system prune -a --volumes
```

---

## 🔒 生产环境注意事项

在生产环境部署时，需要修改以下配置：

1. **修改敏感信息** (`docker-compose.yml`)
   - `SECRET_KEY`: 使用强随机字符串
   - `POSTGRES_PASSWORD`: 使用强密码
   - `PGADMIN_DEFAULT_PASSWORD`: 使用强密码

2. **修改 API Key**
   - 使用正式环境的 API Key
   - 考虑使用环境变量文件（`.env`）

3. **禁用调试模式**
   - 移除 `--reload` 参数
   - 设置 `LOG_LEVEL: WARNING`

4. **配置 HTTPS**
   - 使用 Nginx 反向代理
   - 配置 SSL 证书

5. **数据备份**
   - 定期备份数据库
   - 定期备份数据卷

---

## 🎉 开始测试

环境启动成功后，参考 `PHASE2_TESTING_GUIDE.md` 进行完整的功能测试！

**快速验证 AI 功能**:
1. 启动 Docker 环境
2. 访问 http://localhost:8000/docs
3. 注册用户并登录
4. 测试 `/api/ai/chat` 接口
5. 启动 Flutter APP 进行完整测试

祝测试顺利！🚀

