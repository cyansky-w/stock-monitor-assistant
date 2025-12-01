# 数据库可视化查看指南

## 方案1：pgAdmin（已集成到 Docker，推荐）

### 访问 pgAdmin

1. **打开浏览器访问**: http://localhost:5050

2. **登录信息**:
   - Email: `admin@stockmonitor.com`
   - Password: `admin123`

3. **首次配置数据库连接**:

   点击左侧 "Add New Server"，填写以下信息：

   **General 标签**:
   - Name: `Stock Monitor DB`

   **Connection 标签**:
   - Host name/address: `db` （Docker 网络内部主机名）
   - Port: `5432`
   - Maintenance database: `stock_monitor`
   - Username: `admin`
   - Password: `stock_monitor_2025`
   - Save password: ✅ 勾选

4. **点击 Save** 即可连接

5. **查看表数据**:
   - 展开 `Stock Monitor DB` > `Databases` > `stock_monitor` > `Schemas` > `public` > `Tables`
   - 右键点击表（如 `users` 或 `user_configs`）> `View/Edit Data` > `All Rows`

### pgAdmin 常用操作

- **查询编辑器**: 右键数据库 > `Query Tool`
- **查看表结构**: 右键表 > `Properties`
- **导出数据**: 右键表 > `Import/Export Data`
- **刷新视图**: 右键对象 > `Refresh`

### Docker 命令

```bash
# 启动 pgAdmin
docker-compose up -d pgadmin

# 停止 pgAdmin
docker-compose stop pgadmin

# 查看 pgAdmin 日志
docker logs stock-monitor-pgadmin

# 重启 pgAdmin
docker restart stock-monitor-pgadmin
```

---

## 方案2：DBeaver（独立软件，功能更强大）

### 下载安装

1. **官网**: https://dbeaver.io/download/
2. 下载 **Community Edition**（免费）
3. 安装后打开 DBeaver

### 连接数据库

1. 点击 **Database** > **New Database Connection**
2. 选择 **PostgreSQL**
3. 填写连接信息：
   - Host: `localhost`
   - Port: `5432`
   - Database: `stock_monitor`
   - Username: `admin`
   - Password: `stock_monitor_2025`
4. 点击 **Test Connection**（首次会下载 PostgreSQL 驱动）
5. 点击 **Finish**

### DBeaver 优势

- ✅ 支持多种数据库（MySQL, PostgreSQL, SQLite, MongoDB 等）
- ✅ 强大的 SQL 编辑器（自动补全、语法高亮）
- ✅ ER 图可视化
- ✅ 数据导入导出（Excel, CSV, JSON）
- ✅ 数据库比较和迁移工具

---

## 方案3：TablePlus（现代化界面）

### 下载安装

1. **官网**: https://tableplus.com/
2. 免费版有功能限制，付费版功能完整

### 连接数据库

1. 点击 **Create a new connection**
2. 选择 **PostgreSQL**
3. 填写连接信息（同 DBeaver）
4. 点击 **Connect**

---

## 方案4：VS Code 插件

### 安装插件

在 VS Code 中搜索并安装：
- **PostgreSQL** by Chris Kolkman

### 连接数据库

1. 打开 PostgreSQL 侧边栏
2. 点击 `+` 添加连接
3. 填写连接信息（同上）

---

## 方案5：命令行 psql（适合快速查询）

### 直接连接到 Docker 容器

```bash
# 进入数据库容器
docker exec -it stock-monitor-db psql -U admin -d stock_monitor

# 常用命令
\dt              # 列出所有表
\d users         # 查看 users 表结构
\d user_configs  # 查看 user_configs 表结构

# 查询所有用户
SELECT id, email, role, is_superuser, is_active, created_at FROM users;

# 查询用户配置
SELECT * FROM user_configs;

# 退出
\q
```

---

## 推荐方案对比

| 方案 | 优点 | 缺点 | 推荐场景 |
|------|------|------|----------|
| **pgAdmin** | 已集成 Docker，开箱即用 | 界面稍显传统 | 快速查看，无需安装 |
| **DBeaver** | 功能强大，免费开源 | 需要独立安装 | 专业开发，日常使用 |
| **TablePlus** | 界面现代，体验好 | 免费版功能受限 | 追求美观和易用 |
| **VS Code 插件** | 编辑器内集成 | 功能相对简单 | 开发时快速查询 |
| **psql** | 快速直接 | 无图形界面 | 临时查询，脚本操作 |

---

## 常用 SQL 查询

```sql
-- 查看所有用户
SELECT id, email, username, role, is_superuser, is_active, created_at 
FROM users 
ORDER BY created_at DESC;

-- 查看用户配置
SELECT uc.id, u.email, uc.deploy_mode, uc.created_at
FROM user_configs uc
JOIN users u ON u.id = uc.user_id;

-- 查看超级管理员
SELECT email, role, created_at 
FROM users 
WHERE is_superuser = true;

-- 统计用户数量
SELECT 
    COUNT(*) as total_users,
    COUNT(*) FILTER (WHERE is_superuser = true) as admin_count,
    COUNT(*) FILTER (WHERE is_active = true) as active_count
FROM users;
```

---

## 数据库连接信息汇总

- **Host (外部访问)**: `localhost`
- **Host (Docker 内部)**: `db`
- **Port**: `5432`
- **Database**: `stock_monitor`
- **Username**: `admin`
- **Password**: `stock_monitor_2025`

**pgAdmin 访问**:
- URL: http://localhost:5050
- Email: admin@stockmonitor.com
- Password: admin123

---

## 故障排查

### pgAdmin 无法连接数据库

1. **确认容器运行**:
   ```bash
   docker ps | grep stock-monitor
   ```

2. **检查网络连接**:
   ```bash
   docker exec -it stock-monitor-pgadmin ping db
   ```

3. **重启服务**:
   ```bash
   docker restart stock-monitor-db stock-monitor-pgadmin
   ```

### 外部工具无法连接

1. **确认端口开放**:
   ```bash
   netstat -ano | findstr :5432
   ```

2. **测试连接**:
   ```bash
   docker exec -it stock-monitor-db psql -U admin -d stock_monitor -c "SELECT 1;"
   ```

3. **检查防火墙**: 确保 Windows 防火墙允许 5432 端口

