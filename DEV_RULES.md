# 股票智能盯盘助手 - 开发规则

## 项目架构
- **前端**：Flutter 3.16+ (Windows/Android)，Riverpod状态管理，Hive本地存储
- **后端**：Python FastAPI，用户系统FastAPI-Users，智能体LangChain
- **数据源**：FinanceMCP(主力80%) + 金十API(快讯10%) + mcp-query-table(选股5%) + 雪球MCP(舆情5%可选)
- **数据库**：PostgreSQL/MySQL，预留SQLite本地部署

---

## 核心约束

### 1. 功能开关控制
当前所有高级功能开关均为 **False**，仅预留接口和字段，**不实现逻辑**：

```python
# config.py
ENABLE_RBAC = False          # 角色权限控制
ENABLE_LICENSE = False       # License授权
ENABLE_QUOTA = False         # 配额限制
ENABLE_SUBSCRIPTION = False  # 订阅付费
```

**规则**：
- ✅ 数据模型包含预留字段（role/license_key/subscription_end等）
- ✅ API响应包含这些字段（但值固定或为空）
- ❌ 不实现验证逻辑
- ❌ 不实现权限检查
- ❌ 不实现付费流程

### 2. 数据源路由策略
严格按功能分区，**同类数据只调用一个源**，避免重复：

| 数据类型 | 唯一数据源 | 调用占比 |
|---------|-----------|---------|
| 实时行情 | FinanceMCP | 50% |
| K线/技术指标 | FinanceMCP | 30% |
| 新闻快讯 | 金十API | 10% |
| 选股/龙虎榜 | mcp-query-table | 5% |
| 舆情分析 | 雪球MCP | 5% |

**禁止**：
- ❌ 同时调用多个源获取相同数据
- ❌ 实现数据源切换/降级逻辑（当前版本不需要）
- ❌ 自行爬取数据

**允许**：
- ✅ 预留备用数据源字段
- ✅ 配置文件中定义多个源（但只激活一个）

### 3. 用户角色固定
当前所有用户固定为 **FREE** 角色，权限全开放：

```python
# 用户默认配置
DEFAULT_USER_ROLE = "FREE"
DEFAULT_PERMISSIONS = ["*"]  # 全部权限
```

**规则**：
- ✅ 数据库 users 表保留 role 字段
- ✅ 注册时自动设置 role="FREE"
- ❌ 不检查权限
- ❌ 不限制功能访问
- ❌ 不限制API调用次数

### 4. 部署模式
当前固定为 **cloud** 模式，预留 local/hybrid 接口：

```python
# 部署模式（当前只实现 cloud）
DEPLOY_MODE = "cloud"  # cloud | local | hybrid
```

**规则**：
- ✅ 配置表保留 deploy_mode 字段
- ✅ API返回该字段
- ❌ 不实现 local/hybrid 逻辑
- ❌ 不实现离线数据包

### 5. 语言与国际化
**仅支持中文**，不考虑国际化：

**规则**：
- ✅ 所有 UI 文本直接使用中文字符串
- ✅ API 响应消息使用中文
- ✅ 错误提示使用中文
- ✅ AI Prompt 使用中文
- ❌ 不使用 intl 包
- ❌ 不创建语言文件（如 en.json/zh.json）
- ❌ 不使用翻译函数（如 tr() / i18n.t()）

**示例**：
```dart
// ❌ 错误：使用国际化
Text(AppLocalizations.of(context).welcome)

// ✅ 正确：直接中文
Text('欢迎使用股票盯盘助手')
```

---

## 必须遵守的规范

### 1. 配置文件驱动
所有功能开关通过 `config.py` 控制，**不硬编码判断逻辑**：

```python
# ❌ 错误：硬编码
if user.role == "VIP":
    limit = 100
else:
    limit = 10

# ✅ 正确：配置驱动
if ENABLE_RBAC:
    limit = get_role_limit(user.role)
else:
    limit = None  # 无限制
```

### 2. 预留字段管理
数据模型包含预留字段，但不强制验证：

```python
# users 表模型
class User(Base):
    id = Column(UUID, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    
    # 预留字段（不验证）
    role = Column(String, default="FREE")
    license_key = Column(String, nullable=True)
    subscription_end = Column(DateTime, nullable=True)
```

**规则**：
- ✅ 创建时可以传入预留字段
- ✅ 查询时返回预留字段
- ❌ 不验证字段有效性
- ❌ 不根据字段限制功能

### 3. API响应统一格式
使用 `services/response_messages.py` 管理中文消息：

```python
# response_messages.py
MESSAGES = {
    "AUTH": {
        "LOGIN_SUCCESS": "登录成功",
        "LOGIN_FAILED": "用户名或密码错误",
        "REGISTER_SUCCESS": "注册成功",
    },
    "WATCHLIST": {
        "ADD_SUCCESS": "添加自选股成功",
        "DELETE_SUCCESS": "删除自选股成功",
    }
}

# 使用
return {"code": 200, "message": MESSAGES["AUTH"]["LOGIN_SUCCESS"], "data": user}
```

### 4. AI Prompt 模板
固定中文模板，不支持多语言：

```python
# prompts/stock_analysis.py
SYSTEM_PROMPT = """
你是一位专业的股票分析助手。

要求：
- 使用中文回答
- 客观理性分析
- 提供数据支撑
- 必须包含风险提示
"""

# prompts/stock_analysis.py (增强版)
SYSTEM_PROMPT = """
你是一位专业的股票分析助手，具备以下能力：
1. 实时行情解读和技术分析
2. 技术指标分析（MACD、KDJ、RSI等）
3. 新闻舆情分析
4. 风险评估和策略建议
5. 金融基础知识解答

重要说明：
- 当用户询问股票分析问题时，使用工具获取实时数据进行分析
- 当用户询问金融知识问题（如"什么是K线"、"MACD怎么看"）时，直接用你的知识详细解答
- 自动识别问题类型，无需用户指定

回答要求：
- 使用中文
- 对于股票分析：客观理性，提供数据支撑，必须包含风险提示
- 对于知识问答：通俗易懂，结合实例，层次清晰
"""
```

### 5. 日期/数字格式化
使用自定义函数，不依赖 intl：

```dart
// utils/formatters.dart
String formatPrice(double price) {
  return price.toStringAsFixed(2);
}

String formatPercent(double percent) {
  return "${percent >= 0 ? '+' : ''}${percent.toStringAsFixed(2)}%";
}

String formatDate(DateTime date) {
  return "${date.year}-${date.month.toString().padLeft(2, '0')}-${date.day.toString().padLeft(2, '0')}";
}
```

---

## 禁止事项

### 1. 国际化相关
- ❌ 禁止添加 intl/flutter_localizations 依赖
- ❌ 禁止创建 l10n/i18n 目录
- ❌ 禁止使用 Locale/LocalizationsDelegate
- ❌ 禁止创建多语言 JSON/ARB 文件

### 2. 权限检查相关
- ❌ 禁止硬编码权限检查逻辑（除非 ENABLE_RBAC=True）
- ❌ 禁止根据 role 字段限制功能
- ❌ 禁止实现配额检查

### 3. 数据源调用
- ❌ 禁止直接调用多个数据源获取相同数据
- ❌ 禁止实现数据源聚合逻辑
- ❌ 禁止自行爬取股票数据

### 4. 字段用途修改
- ❌ 禁止修改预留字段的原始用途
- ❌ 禁止删除预留字段
- ❌ 禁止将预留字段用作其他功能

---

## 开发工作流

### 1. 环境准备
```bash
# 后端环境
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 前端环境
cd frontend
flutter pub get
```

### 2. 开发启动
```bash
# 启动数据库
docker-compose up -d db redis

# 启动后端（开发模式）
cd backend
uvicorn main:app --reload

# 启动前端（Windows桌面）
cd frontend
flutter run -d windows
```

### 3. 测试
```bash
# 后端测试
cd backend
pytest

# 前端测试
cd frontend
flutter test
```

### 4. 代码检查
```bash
# 后端代码检查
cd backend
flake8 .
black --check .

# 前端代码检查
cd frontend
flutter analyze
dart format --set-exit-if-changed .
```

---

## 快捷命令速查

| 命令 | 说明 |
|------|------|
| `backend-test` | 运行后端测试 |
| `frontend-run` | 启动前端（Windows） |
| `docker-up` | 启动 Docker 服务 |
| `docker-down` | 停止 Docker 服务 |
| `db-migrate` | 数据库迁移 |
| `db-rollback` | 数据库回滚 |

---

## Git 提交规范

使用约定式提交（Conventional Commits）：

```
<type>(<scope>): <subject>

<body>

<footer>
```

**类型（type）**：
- `feat`: 新功能
- `fix`: 修复 bug
- `docs`: 文档修改
- `style`: 代码格式（不影响功能）
- `refactor`: 重构
- `test`: 测试相关
- `chore`: 构建/工具相关

**示例**：
```bash
git commit -m "feat(auth): 实现用户注册接口"
git commit -m "fix(watchlist): 修复自选股删除失败的问题"
git commit -m "docs(readme): 更新部署文档"
```

---

## 文件结构规范

### 后端目录结构
```
backend/
├── app/
│   ├── api/              # API 路由
│   ├── models/           # 数据模型
│   ├── services/         # 业务逻辑
│   ├── agents/           # AI 智能体
│   │   ├── stock_agent.py   # 股票分析智能体
│   │   └── prompts.py       # Prompt模板（含知识问答能力）
│   ├── data_sources/     # 数据源适配器
│   ├── utils/            # 工具函数
│   └── config.py         # 配置文件
├── tests/                # 测试文件
├── requirements.txt      # 依赖清单
└── main.py              # 入口文件
```

### 前端目录结构
```
frontend/
├── lib/
│   ├── main.dart         # 入口文件
│   ├── providers/        # Riverpod 状态管理
│   ├── pages/            # 页面
│   ├── widgets/          # 通用组件
│   ├── services/         # API 服务
│   ├── models/           # 数据模型
│   └── utils/            # 工具函数
├── test/                 # 测试文件
└── pubspec.yaml          # 依赖清单
```

---

## 金融知识问答规范

### 1. 问答能力
AI智能体具备两种模式：
- **股票分析模式**：调用工具获取实时数据，分析具体股票
- **知识问答模式**：利用AI自身知识，回答金融基础问题

### 2. 自动识别
智能体通过Prompt自动判断问题类型：
```python
# 股票分析问题示例（会调用工具）
"分析一下比亚迪今天的走势"
"帮我对比贵州茅台和五粮液"

# 知识问答问题示例（不调用工具）
"什么是K线图？"
"MACD金叉是什么意思？"
"如何设置止损？"
```

### 3. 回答要求
- 知识问答要通俗易懂，结合实例
- 必要时包含风险提示
- 层次清晰，便于理解
- 使用Markdown格式

---

## 注意事项

1. **功能边界明确**：当前版本只实现核心盯盘功能，不做过度设计
2. **预留字段合理**：为未来扩展预留接口，但不影响当前实现
3. **数据源单一**：每类数据只用一个源，保持简单
4. **纯中文系统**：不考虑国际化，降低复杂度
5. **配置驱动**：通过开关控制功能，便于后续扩展
6. **知识问答简单化**：利用AI能力，不构建复杂知识库

---

**版本**: v1.0  
**更新日期**: 2025年11月30日  
**适用阶段**: Phase 1 - Phase 6


