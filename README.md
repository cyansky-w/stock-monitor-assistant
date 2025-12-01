# 股票智能盯盘助手

基于AI智能体的股票实时监控助手，为投资者提供7×24小时智能盯盘、异动预警、行情分析和策略建议服务。

## ✨ 核心特性

- 🤖 **AI智能分析**：基于LangChain的智能体，提供专业股票分析和策略建议
- 📚 **金融知识问答**：AI自动识别问题类型，解答炒股基础、K线图解读、技术指标等问题
- ⚡ **实时预警**：异动监控、涨跌停提醒、大单追踪
- 📊 **多维数据**：整合多数据源，提供全面市场视角
- 💻 **跨平台**：支持Windows桌面和Android移动端
- 🔔 **智能推送**：关键信息实时通知，不错过任何机会

## 🏗️ 技术架构

```
前端：Flutter 3.16+ (Windows/Android) + Riverpod + Hive
后端：Python FastAPI + FastAPI-Users + LangChain
数据：FinanceMCP + 金十API + mcp-query-table + 雪球MCP
数据库：PostgreSQL/MySQL + Redis
```

## 📂 项目结构

```
stock-monitor-assistant/
├── backend/              # Python FastAPI 后端
├── frontend/             # Flutter 前端
├── docs/                 # 文档
├── scripts/              # 脚本工具
├── docker-compose.yml    # Docker编排
├── PROJECT_PLAN.md       # 项目规划
├── DEV_RULES.md          # 开发规则
└── README.md             # 本文件
```

## 🚀 快速开始

> 📖 **完整启动指南**: [GETTING_STARTED.md](GETTING_STARTED.md)

### 方式一：使用 Docker（推荐）

```bash
# 1. 克隆项目
git clone <repository_url>
cd stock-monitor-assistant

# 2. 启动所有服务
docker-compose up -d

# 3. 访问应用
# 后端API: http://localhost:8000
# API文档: http://localhost:8000/docs
# 管理后台: http://localhost:5050 (pgAdmin)
```

### 方式二：使用快速启动脚本

**Windows**:
```bash
# 一键初始化环境
scripts\setup_all.bat

# 启动后端
scripts\start_backend.bat

# 启动 Flutter 前端
scripts\start_flutter.bat

# 启动管理后台（可选）
scripts\start_admin.bat
```

**macOS/Linux**:
```bash
# 一键初始化环境
./scripts/setup_all.sh

# 启动后端
./scripts/start_backend.sh

# 启动 Flutter 前端
./scripts/start_flutter.sh

# 启动管理后台（可选）
./scripts/start_admin.sh
```

### 方式三：手动安装

详细步骤请查看 [完整启动指南](GETTING_STARTED.md)

## 📖 文档

### 核心文档
- [项目规划](PROJECT_PLAN.md) - 完整的功能设计和开发计划
- [开发规则](DEV_RULES.md) - 编码规范和架构约束
- [快速开始](GETTING_STARTED.md) - 完整启动指南
- [API文档](http://localhost:8000/docs) - 启动后端后访问

### 阶段文档
- [阶段二总结](PHASE2_SUMMARY.md) - AI 对话功能完成总结 ⭐ 最新
- [Docker 快速启动](PHASE2_DOCKER_QUICKSTART.md) - Docker 环境快速部署
- [阶段二测试指南](PHASE2_TESTING_GUIDE.md) - 功能测试说明

### 功能文档
- [用户配置指南](USER_AI_CONFIG_GUIDE.md) - 用户个人 AI 配置说明
- [Docker 配置指南](DOCKER_USER_CONFIG_GUIDE.md) - Docker 环境用户配置
- [快速参考](QUICK_REFERENCE.md) - 常用命令和技巧

## 🔧 开发命令

```bash
# 后端测试
cd backend && pytest

# 前端测试
cd frontend && flutter test

# 代码格式化（后端）
cd backend && black .

# 代码格式化（前端）
cd frontend && dart format .

# 数据库迁移
cd backend && alembic upgrade head

# 构建前端
cd frontend && flutter build windows --release  # Windows
cd frontend && flutter build apk --release      # Android
```

## 📊 开发进度

### ✅ Phase 1: 基础框架搭建 (已完成)
- ✅ 项目结构初始化
- ✅ 用户认证系统 (FastAPI-Users + JWT)
- ✅ 数据库模型 (PostgreSQL + SQLAlchemy)
- ✅ Docker环境 (docker-compose)

### 🚧 Phase 2: AI 对话功能 (进行中) ⭐
**已完成**：
- ✅ AI 服务集成 (LangChain + OpenAI)
- ✅ 流式对话接口 (SSE)
- ✅ 对话历史管理
- ✅ 图表可视化 (fl_chart)
- ✅ 深度思考展示
- ✅ 用户个人配置后端 (本地加密存储)

**未完成**：
- [ ] 设置页面 (API Key 配置界面)
- [ ] 聊天界面 UI 优化
- [ ] 深色模式
- [ ] 图表交互优化

### 📅 Phase 3: 数据源集成 (计划中)
- [ ] 实时股票数据 API
- [ ] 自选股管理
- [ ] K线图展示
- [ ] 技术指标计算

### 📅 Phase 4: 智能预警 (计划中)
- [ ] 价格监控
- [ ] 技术指标预警
- [ ] 推送通知

### 📅 Phase 5: 高级功能 (计划中)
- [ ] AI 策略推荐
- [ ] 回测系统
- [ ] 组合分析

## 🎯 里程碑

- ✅ **Phase 1** (2025.11.30): 基础框架搭建完成
- 🚧 **Phase 2** (进行中): AI 对话功能（后端完成，前端 UI 待优化）
- 📅 **Phase 3** (计划中): 数据源集成
- 📅 **Phase 4** (计划中): 智能预警
- 📅 **MVP版本** (未来): 完整功能 + 测试

## 🔐 安全说明

- 所有API使用JWT Token认证
- 密码使用bcrypt哈希存储
- 支持HTTPS加密传输
- 防SQL注入/XSS攻击

## 📄 开源协议

MIT License

## 🤝 贡献指南

1. Fork本项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: 添加某个功能'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启Pull Request

## 📮 联系方式

- Issue: [GitHub Issues](../../issues)
- Email: your-email@example.com

## ⚠️ 免责声明

本软件仅供学习和研究使用，不构成任何投资建议。股市有风险，投资需谨慎。使用本软件进行投资决策所产生的任何损失，开发者不承担任何责任。

---

**当前状态**: 🚧 Phase 2 开发中（后端完成，前端 UI 待优化）  
**项目启动**: 2025年11月30日  
**最近更新**: 2025年12月2日  
**Phase 2 进度**: ✅ 后端 API 完成 | ⚠️ 前端 UI 待优化


