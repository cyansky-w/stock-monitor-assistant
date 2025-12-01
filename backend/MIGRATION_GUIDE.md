# 数据库迁移管理指南

## 当前方式 vs Alembic

### 当前方式（适合快速开发）

```python
# 启动时自动创建表（如果不存在）
await create_db_and_tables()
```

**优点**：
- ✅ 简单快速，适合 Phase 1 开发
- ✅ 自动化，无需手动操作
- ✅ 安全，不会删除已有数据

**缺点**：
- ❌ 无法追踪表结构变更历史
- ❌ 无法回滚变更
- ❌ 修改字段时可能出问题
- ❌ 团队协作时难以同步

---

## 升级到 Alembic（推荐用于生产）

### 1. 安装 Alembic

已包含在 `requirements.txt` 中：
```txt
alembic>=1.13.0
```

### 2. 初始化 Alembic

```bash
cd backend
alembic init alembic
```

这会创建：
```
backend/
├── alembic/
│   ├── versions/      # 迁移脚本目录
│   ├── env.py         # Alembic 环境配置
│   └── script.py.mako # 模板文件
└── alembic.ini        # Alembic 配置文件
```

### 3. 配置 Alembic

编辑 `alembic/env.py`：

```python
from app.models.database import Base
from app.models.user import User
from app.models.user_config import UserConfig

# 设置 target_metadata
target_metadata = Base.metadata
```

编辑 `alembic.ini`：

```ini
# 修改数据库连接字符串
sqlalchemy.url = postgresql+asyncpg://admin:stock_monitor_2025@localhost:5432/stock_monitor
```

或者使用环境变量：

```python
# alembic/env.py
from app.config import settings
config.set_main_option('sqlalchemy.url', settings.DATABASE_URL)
```

### 4. 创建初始迁移

```bash
# 自动检测当前模型，生成初始迁移脚本
alembic revision --autogenerate -m "Initial migration"

# 查看生成的脚本
cat alembic/versions/xxxx_initial_migration.py
```

### 5. 应用迁移

```bash
# 应用所有迁移
alembic upgrade head

# 查看当前版本
alembic current

# 查看迁移历史
alembic history --verbose
```

### 6. 日常使用流程

#### 修改模型后创建迁移

```bash
# 1. 修改 app/models/user.py（例如添加新字段）
# 2. 自动生成迁移脚本
alembic revision --autogenerate -m "Add phone field to users"

# 3. 检查生成的脚本（重要！）
cat alembic/versions/xxxx_add_phone_field_to_users.py

# 4. 应用迁移
alembic upgrade head
```

#### 回滚迁移

```bash
# 回滚一个版本
alembic downgrade -1

# 回滚到指定版本
alembic downgrade <revision_id>

# 完全回滚
alembic downgrade base
```

### 7. 修改启动逻辑

从 `main.py` 中移除自动创建表：

```python
# 修改前（当前方式）
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("正在初始化数据库...")
    await create_db_and_tables()  # ← 移除这行
    logger.info("数据库初始化完成")
    yield
    logger.info("应用关闭")
```

```python
# 修改后（使用 Alembic）
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 数据库迁移由 Alembic 管理，不在应用启动时执行
    logger.info("应用启动完成")
    yield
    logger.info("应用关闭")
```

### 8. Docker 集成

在 `docker-compose.yml` 中添加迁移步骤：

```yaml
services:
  backend:
    # ... 其他配置 ...
    command: >
      sh -c "alembic upgrade head && 
             uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
```

或创建初始化脚本 `backend/docker-entrypoint.sh`：

```bash
#!/bin/sh
set -e

echo "Running database migrations..."
alembic upgrade head

echo "Starting application..."
exec uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

## 迁移时机建议

### 当前阶段（Phase 1-2）：保持现有方式
- ✅ 快速迭代开发
- ✅ 表结构变化频繁
- ✅ 单人开发

### 何时升级到 Alembic：
- 🔄 **Phase 3+** 或准备上线时
- 👥 多人协作开发
- 🏭 准备部署到生产环境
- 📊 需要追踪数据库变更历史

---

## 常用命令速查

```bash
# 创建新迁移（自动检测）
alembic revision --autogenerate -m "描述"

# 创建空迁移（手动编写）
alembic revision -m "描述"

# 应用迁移
alembic upgrade head          # 升级到最新
alembic upgrade +1            # 升级一个版本
alembic upgrade <revision>    # 升级到指定版本

# 回滚迁移
alembic downgrade -1          # 回滚一个版本
alembic downgrade <revision>  # 回滚到指定版本
alembic downgrade base        # 完全回滚

# 查看状态
alembic current               # 当前版本
alembic history               # 迁移历史
alembic heads                 # 最新版本
alembic show <revision>       # 查看特定迁移详情

# 生成 SQL（不执行）
alembic upgrade head --sql    # 查看将要执行的 SQL
```

---

## 故障排查

### 问题1：Alembic 检测不到模型变更

**原因**：模型未被导入到 `env.py`

**解决**：
```python
# alembic/env.py
from app.models.user import User
from app.models.user_config import UserConfig
# 导入所有模型...
```

### 问题2：迁移冲突

**原因**：多人开发时创建了不同的迁移分支

**解决**：
```bash
# 合并迁移分支
alembic merge heads -m "Merge migrations"
alembic upgrade head
```

### 问题3：需要手动调整自动生成的迁移

**步骤**：
1. 生成迁移后，**务必检查**生成的脚本
2. 手动调整不正确的地方
3. 再执行迁移

---

## 总结

| 特性 | 当前方式 | Alembic |
|------|----------|---------|
| 适用场景 | 快速开发 | 生产环境 |
| 复杂度 | 简单 | 中等 |
| 版本控制 | ❌ 无 | ✅ 有 |
| 回滚能力 | ❌ 无 | ✅ 有 |
| 团队协作 | ⚠️ 较难 | ✅ 友好 |
| 变更追踪 | ❌ 无 | ✅ 完整 |
| 学习成本 | 低 | 中 |

**建议**：
- **现在**：保持当前方式，专注于功能开发
- **Phase 3+**：迁移到 Alembic，为生产做准备

