# Docker 环境下的用户 AI 配置指南

## 🐳 Docker 架构说明

在 Docker 环境下，用户的敏感配置采用**本地加密文件存储**方案：

```
宿主机                          Docker 容器
┌─────────────────────┐        ┌─────────────────────┐
│                     │        │                     │
│  ./user_configs/    │───────▶│  /app/user_configs/ │
│  ├─ user1.enc       │ Volume │  ├─ user1.enc       │
│  ├─ user2.enc       │ Mount  │  ├─ user2.enc       │
│  └─ user3.enc       │        │  └─ user3.enc       │
│                     │        │                     │
│  [本地存储]          │        │  [容器读写]          │
└─────────────────────┘        └─────────────────────┘
```

## 🔒 安全特性

### 1. 数据存储位置

| 数据类型 | 存储位置 | 说明 |
|---------|---------|------|
| **敏感配置** (API Key) | 宿主机 `./user_configs/` | 加密文件，本地存储 |
| **普通配置** (主题等) | PostgreSQL Volume | Docker Volume，本地存储 |
| **数据库数据** | `postgres_data` Volume | Docker Volume，本地存储 |

### 2. 加密机制

```python
# 使用 Fernet 对称加密
encryption_key = derive_from(CONFIG_ENCRYPTION_KEY)
encrypted_data = Fernet(encryption_key).encrypt(json.dumps(config))
```

## 🚀 快速开始

### 1. 启动 Docker 环境

```bash
# 启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps
```

### 2. 运行数据库迁移

```bash
# 进入后端容器
docker exec -it stock-monitor-backend bash

# 运行迁移脚本
python scripts/add_ai_config_fields.py

# 退出容器
exit
```

### 3. 配置加密密钥（重要！）

编辑 `docker-compose.yml`，修改加密密钥：

```yaml
environment:
  CONFIG_ENCRYPTION_KEY: "your-very-strong-secret-key-here"
```

**⚠️ 警告**：
- 密钥至少 32 个字符
- 密钥改变后，旧配置文件无法解密
- 生产环境务必使用强密钥

### 4. 用户配置 API Key

用户可以通过以下方式配置：

#### 方式 1: API 调用

```bash
curl -X PUT http://localhost:8000/api/user/config \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "openai_api_key": "sk-your-personal-key",
    "openai_base_url": "https://api.openai.com/v1",
    "openai_model": "gpt-4"
  }'
```

#### 方式 2: 前端界面（待开发）

通过设置页面输入配置。

## 📂 目录结构

```
stock-monitor-assistant/
├── user_configs/              # 用户配置目录（挂载到容器）
│   ├── README.md
│   ├── {user_id_1}.enc        # 用户1的加密配置
│   ├── {user_id_2}.enc        # 用户2的加密配置
│   └── ...
├── docker-compose.yml         # Docker 编排文件
└── backend/
    ├── app/
    │   └── services/
    │       └── local_config_storage.py  # 本地存储服务
    └── scripts/
        └── add_ai_config_fields.py      # 迁移脚本
```

## 🔧 环境变量说明

在 `docker-compose.yml` 中配置：

```yaml
environment:
  # 用户配置存储目录
  USER_CONFIG_DIR: /app/user_configs
  
  # 加密密钥（务必修改！）
  CONFIG_ENCRYPTION_KEY: change-this-to-a-strong-secret-key-2025
  
  # 数据库连接
  DATABASE_URL: postgresql+asyncpg://admin:stock_monitor_2025@db:5432/stock_monitor
  
  # 系统默认 AI 配置（用户未配置时使用）
  OPENAI_API_KEY: sk-your-default-key
  OPENAI_BASE_URL: https://api.openai.com/v1
  OPENAI_MODEL: gpt-4
```

## 📊 数据流程

### 用户配置 API Key

```
1. 用户通过 API 提交配置
   ↓
2. 后端接收请求（user_config.py）
   ↓
3. 调用 local_config_storage.save_ai_config()
   ↓
4. 加密并写入 /app/user_configs/{user_id}.enc
   ↓
5. 文件通过 Volume 同步到宿主机 ./user_configs/
   ↓
6. 配置持久化在本地磁盘
```

### AI 服务调用

```
1. 用户发起 AI 对话
   ↓
2. 后端获取用户配置（user_config_service）
   ↓
3. 从本地文件加载 API Key
   ├─ 有配置：使用用户个人 API Key
   └─ 无配置：使用系统默认 API Key
   ↓
4. 调用 AI 服务（ai_service.py）
```

## 🔍 检查配置

### 查看用户配置文件

```bash
# 在宿主机上
ls -lh user_configs/

# 输出示例
-rw-r--r-- 1 user user  256 Dec  1 10:00 550e8400-e29b-41d4-a716-446655440000.enc
-rw-r--r-- 1 user user  256 Dec  1 10:05 6ba7b810-9dad-11d1-80b4-00c04fd430c8.enc
```

### 查看容器内文件

```bash
docker exec -it stock-monitor-backend ls -lh /app/user_configs/
```

### 测试配置服务

```bash
docker exec -it stock-monitor-backend python scripts/test_user_config.py
```

## 🛠️ 故障排查

### 问题 1: 配置文件未持久化

**症状**：容器重启后配置丢失

**原因**：Volume 未正确挂载

**解决**：

```yaml
# 检查 docker-compose.yml
volumes:
  - ./user_configs:/app/user_configs  # 确保此行存在
```

### 问题 2: 解密失败

**症状**：`cryptography.fernet.InvalidToken`

**原因**：
1. 加密密钥改变
2. 文件损坏

**解决**：

```bash
# 删除旧配置文件，让用户重新配置
rm user_configs/{user_id}.enc
```

### 问题 3: 权限问题

**症状**：`Permission denied`

**解决**：

```bash
# 修改目录权限
chmod 755 user_configs
chmod 644 user_configs/*.enc
```

## 🔄 备份与恢复

### 备份用户配置

```bash
# 方法 1: 直接复制目录
tar -czf user_configs_backup_$(date +%Y%m%d).tar.gz user_configs/

# 方法 2: 使用 Docker volume 备份
docker run --rm \
  -v $(pwd)/user_configs:/source \
  -v $(pwd)/backup:/backup \
  alpine tar -czf /backup/user_configs.tar.gz -C /source .
```

### 恢复配置

```bash
# 解压备份
tar -xzf user_configs_backup_20241201.tar.gz

# 重启容器
docker-compose restart backend
```

## 🔐 生产环境建议

### 1. 强化加密密钥

```bash
# 生成强密钥
openssl rand -hex 32

# 在 docker-compose.yml 中使用
CONFIG_ENCRYPTION_KEY: "生成的64字符密钥"
```

### 2. 限制目录权限

```bash
# 只允许 root 和容器用户访问
chmod 700 user_configs
```

### 3. 定期备份

```bash
# 添加到 cron
0 2 * * * cd /path/to/stock-monitor-assistant && tar -czf backup/user_configs_$(date +\%Y\%m\%d).tar.gz user_configs/
```

### 4. 监控文件大小

```bash
# 检查配置文件数量
watch -n 60 'ls -1 user_configs/*.enc | wc -l'
```

## 📞 技术支持

### 日志查看

```bash
# 后端日志
docker logs -f stock-monitor-backend

# 查看配置服务日志
docker logs stock-monitor-backend | grep "local_config"
```

### 进入容器调试

```bash
# 进入容器
docker exec -it stock-monitor-backend bash

# 检查环境变量
env | grep CONFIG

# 查看文件
ls -la /app/user_configs/
```

## 🎯 最佳实践

1. ✅ **定期备份** `user_configs` 目录
2. ✅ **使用强加密密钥**（至少 32 字符）
3. ✅ **限制目录访问权限**
4. ✅ **监控磁盘空间**
5. ✅ **日志审计**：记录配置变更
6. ❌ **不要手动修改** `.enc` 文件
7. ❌ **不要提交** `user_configs/` 到 Git

## 🔗 相关文档

- [用户配置功能指南](USER_AI_CONFIG_GUIDE.md)
- [Docker 快速启动](PHASE2_DOCKER_QUICKSTART.md)
- [变更日志](CHANGELOG_USER_AI_CONFIG.md)

