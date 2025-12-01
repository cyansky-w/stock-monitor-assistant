# 股票智能盯盘助手 - 完整项目企划书

## 📋 一、项目概述

### 1.1 项目定位
基于AI智能体的股票实时监控助手，为投资者提供7×24小时智能盯盘、异动预警、行情分析和策略建议服务。

### 1.2 目标用户
- 个人投资者（散户）
- 短线交易者
- 量化交易爱好者

### 1.3 核心价值
- ✅ **解放双手**：AI替代人工盯盘，不错过关键信息
- ✅ **智能分析**：多维度数据整合，生成可执行建议
- ✅ **实时预警**：异动/涨停/跌停/大单即时推送
- ✅ **跨平台**：Windows桌面+Android手机同步

---

## 🏗️二、技术架构

### 2.1 技术栈总览

```
┌─────────────────────────────────────────────┐
│           前端层 (Flutter 3.16+)             │
│  Windows桌面版 + Android移动版               │
│  Riverpod状态管理 + Hive本地缓存             │
└─────────────────┬───────────────────────────┘
                  │ REST API / WebSocket
┌─────────────────▼───────────────────────────┐
│          后端层 (Python FastAPI)             │
│  FastAPI-Users认证 + LangChain智能体         │
└─────────────────┬───────────────────────────┘
                  │
        ┌─────────┼─────────┐
        ▼         ▼         ▼
  ┌─────────┐ ┌──────┐ ┌──────────┐
  │ Finance │ │ 金十  │ │  雪球     │
  │   MCP   │ │ API  │ │  MCP     │
  │  (80%)  │ │(10%) │ │  (5%)    │
  └─────────┘ └──────┘ └──────────┘
                  │
        ┌─────────▼─────────┐
        │  PostgreSQL/MySQL  │
        │  (用户+配置+历史)  │
        └────────────────────┘
```

### 2.2 开发环境
- **前端**：Flutter 3.16+, Dart 3.0+
- **后端**：Python 3.11+, FastAPI 0.104+
- **数据库**：PostgreSQL 15+ (生产) / SQLite (本地)
- **缓存**：Redis 7+ (可选)
- **容器**：Docker + Docker Compose

---

## 🎯 三、功能模块设计

### 3.1 功能架构图

```
股票智能盯盘助手
├── 1. 用户系统 (10%)
│   ├── 注册/登录/登出
│   ├── 个人信息管理
│   └── 设备多端同步
│
├── 2. 自选股管理 (15%)
│   ├── 添加/删除自选股
│   ├── 自选股分组
│   ├── 实时行情展示
│   └── 涨跌排行榜
│
├── 3. 智能盯盘 (30%) ⭐核心
│   ├── 实时价格监控
│   ├── 自定义预警规则
│   ├── 异动识别 (涨停/跌停/大单/快速拉升)
│   ├── 技术形态识别 (突破/回调)
│   └── 消息推送 (桌面/手机通知)
│
├── 4. AI智能体 (25%) ⭐核心优先
│   ├── **金融知识问答** (Phase 2 优先实现，验证AI能力)
│   │   └── AI自动识别并回答基础知识问题
│   ├── 行情解读 (多股对比分析)
│   ├── 策略建议 (买入/卖出时机)
│   ├── 新闻舆情分析
│   ├── 风险评估
│   └── 对话式交互
│
├── 5. 数据看板 (10%)
│   ├── 市场热点追踪
│   ├── 板块资金流向
│   ├── 龙虎榜数据
│   └── 大盘走势
│
└── 6. 历史回溯 (10%)
    ├── 预警历史
    ├── 交易日志
    └── 策略回测 (V2)
```

### 3.2 数据源分配策略

| 功能模块 | 主数据源 | 备用源 | 调用占比 |
|---------|---------|--------|---------|
| 实时行情 | FinanceMCP | - | 50% |
| K线/技术指标 | FinanceMCP | - | 30% |
| 新闻快讯 | 金十API | - | 10% |
| 选股/龙虎榜 | mcp-query-table | - | 5% |
| 舆情分析 | 雪球MCP | - | 5% |

---

## 📊 四、数据库设计

### 4.1 核心表结构

```sql
-- 用户表
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    username VARCHAR(100),
    role VARCHAR(20) DEFAULT 'FREE',  -- 预留字段
    license_key VARCHAR(100),          -- 预留字段
    subscription_end TIMESTAMP,        -- 预留字段
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- 自选股表
CREATE TABLE watchlists (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    stock_code VARCHAR(20) NOT NULL,
    stock_name VARCHAR(100),
    group_name VARCHAR(50) DEFAULT '默认分组',
    sort_order INT DEFAULT 0,
    added_at TIMESTAMP DEFAULT NOW()
);

-- 预警规则表
CREATE TABLE alert_rules (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    stock_code VARCHAR(20) NOT NULL,
    rule_type VARCHAR(50) NOT NULL,  -- price_up/price_down/volume_spike/breakout
    condition_value JSONB NOT NULL,  -- {"threshold": 5.0, "operator": ">"}
    is_active BOOLEAN DEFAULT TRUE,
    notify_methods JSONB DEFAULT '["push", "local"]',
    created_at TIMESTAMP DEFAULT NOW()
);

-- 预警历史表
CREATE TABLE alert_history (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    rule_id INT REFERENCES alert_rules(id) ON DELETE SET NULL,
    stock_code VARCHAR(20),
    alert_type VARCHAR(50),
    trigger_price DECIMAL(10, 2),
    message TEXT,
    is_read BOOLEAN DEFAULT FALSE,
    triggered_at TIMESTAMP DEFAULT NOW()
);

-- AI对话历史表
CREATE TABLE ai_conversations (
    id SERIAL PRIMARY KEY,
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    session_id UUID NOT NULL,
    role VARCHAR(20) NOT NULL,  -- user/assistant
    content TEXT NOT NULL,
    metadata JSONB,  -- 相关股票、数据源等
    created_at TIMESTAMP DEFAULT NOW()
);

-- 配置表
CREATE TABLE user_configs (
    user_id UUID PRIMARY KEY REFERENCES users(id) ON DELETE CASCADE,
    deploy_mode VARCHAR(20) DEFAULT 'cloud',  -- cloud/local/hybrid 预留
    push_enabled BOOLEAN DEFAULT TRUE,
    market_open_notify BOOLEAN DEFAULT TRUE,
    theme VARCHAR(20) DEFAULT 'light',
    updated_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🔌 五、API设计

### 5.1 用户认证
```
POST   /api/auth/register          # 注册
POST   /api/auth/login             # 登录
POST   /api/auth/logout            # 登出
GET    /api/auth/me                # 获取当前用户信息
PATCH  /api/auth/me                # 更新用户信息
```

### 5.2 自选股管理
```
GET    /api/watchlist              # 获取自选股列表
POST   /api/watchlist              # 添加自选股
DELETE /api/watchlist/{id}         # 删除自选股
PATCH  /api/watchlist/{id}         # 更新分组/排序
GET    /api/watchlist/quotes       # 批量获取自选股实时行情
```

### 5.3 行情数据
```
GET    /api/quote/{stock_code}                  # 实时行情
GET    /api/kline/{stock_code}?period=1d        # K线数据
GET    /api/market/hotspots                     # 市场热点
GET    /api/market/sectors                      # 板块资金流向
GET    /api/market/dragon-tiger                 # 龙虎榜
```

### 5.4 预警系统
```
GET    /api/alerts/rules           # 获取预警规则列表
POST   /api/alerts/rules           # 创建预警规则
PATCH  /api/alerts/rules/{id}      # 更新规则
DELETE /api/alerts/rules/{id}      # 删除规则
GET    /api/alerts/history         # 预警历史
PATCH  /api/alerts/history/{id}/read  # 标记已读
WebSocket /ws/alerts               # 实时预警推送
```

### 5.5 AI智能体
```
POST   /api/ai/chat                # 对话接口（智能体自动判断问题类型）
GET    /api/ai/analyze/{stock_code}  # 单股分析
POST   /api/ai/compare             # 多股对比
GET    /api/ai/strategy            # 策略建议
GET    /api/ai/news-sentiment      # 新闻舆情分析
```

### 5.6 配置管理
```
GET    /api/config                 # 获取用户配置
PATCH  /api/config                 # 更新配置
```

---

## 🎨 六、前端页面设计

### 6.1 页面结构

```
App (MaterialApp)
├── 启动页 (SplashScreen)
├── 登录/注册页 (AuthPage)
└── 主框架 (MainScaffold)
    ├── 底部导航栏 (BottomNavigationBar)
    │   ├── 📊 首页 (HomePage)
    │   ├── 📈 自选 (WatchlistPage)
    │   ├── 🤖 AI助手 (AIAssistantPage)
    │   └── 👤 我的 (ProfilePage)
    │
    └── 子页面
        ├── 股票详情页 (StockDetailPage)
        ├── 预警设置页 (AlertSettingsPage)
        ├── 预警历史页 (AlertHistoryPage)
        ├── 新闻列表页 (NewsListPage)
        └── 设置页 (SettingsPage)
```

### 6.2 首页布局 (HomePage)

```
┌─────────────────────────────────┐
│  📊 市场概览                     │
│  上证指数 3245.67 ↑0.85%         │
│  深证成指 11234.56 ↑1.23%        │
├─────────────────────────────────┤
│  🔥 今日热点                     │
│  • AI概念板块领涨                │
│  • 新能源汽车走强                │
├─────────────────────────────────┤
│  ⚡ 实时异动 (3)                 │
│  [比亚迪] 涨停 305.60 ↑10.01%   │
│  [宁德时代] 大单买入 184.30 ↑5.2%│
├─────────────────────────────────┤
│  🔔 预警消息 (2)                 │
│  [贵州茅台] 价格突破1800元        │
└─────────────────────────────────┘
```

### 6.3 自选股页面 (WatchlistPage)

```
┌─────────────────────────────────┐
│  📈 自选股 (12)        [+添加]   │
│  ┌────────────────────────────┐ │
│  │ 默认分组 ▼                  │ │
│  ├────────────────────────────┤ │
│  │ 比亚迪     002594           │ │
│  │ 305.60  ↑30.60  +10.01%    │ │
│  │ [⚡涨停] [💰大单]           │ │
│  ├────────────────────────────┤ │
│  │ 宁德时代   300750           │ │
│  │ 184.30  ↑9.10  +5.19%      │ │
│  ├────────────────────────────┤ │
│  │ 贵州茅台   600519           │ │
│  │ 1805.00  ↓12.50  -0.69%    │ │
│  └────────────────────────────┘ │
│  [长按拖动排序 | 左滑删除]       │
└─────────────────────────────────┘
```

### 6.4 AI助手页面 (AIAssistantPage)

```
┌─────────────────────────────────┐
│  🤖 AI智能助手                   │
│  ┌────────────────────────────┐ │
│  │ 用户: 分析一下比亚迪今天的走势│ │
│  ├────────────────────────────┤ │
│  │ AI: 📊 比亚迪(002594)今日涨停│ │
│  │ • 开盘价: 278.50            │ │
│  │ • 涨停价: 305.60 (+10.01%) │ │
│  │ • 成交量: 150万手 (放量)    │ │
│  │                             │ │
│  │ 💡 分析:                    │ │
│  │ 1. 受新能源政策利好影响      │ │
│  │ 2. 技术上突破60日均线        │ │
│  │ 3. 资金流入明显              │ │
│  │                             │ │
│  │ ⚠️ 建议: 涨停板追高风险大... │ │
│  └────────────────────────────┘ │
│  [输入框...]              [发送] │
└─────────────────────────────────┘
```

---

## 🚀 七、开发阶段规划

**开发策略说明**：
- 🎯 **Phase 2 优先验证 AI 核心能力**，降低技术风险
- 📊 金融知识问答不依赖复杂数据源，便于快速验证
- 🔄 验证成功后再接入实时数据，逐步完善AI功能
- ⚡ 采用"先核心后辅助"的开发顺序，确保项目价值最大化

---

### Phase 1: 基础框架搭建 (Week 1-2)

**后端任务**
- [ ] 项目结构初始化
- [ ] FastAPI + FastAPI-Users 认证系统
- [ ] 数据库模型定义
- [ ] 基础API接口 (注册/登录)
- [ ] Docker环境配置

**前端任务**
- [ ] Flutter项目初始化
- [ ] Riverpod状态管理配置
- [ ] 路由框架搭建
- [ ] 登录/注册页面
- [ ] 主框架布局

**交付物**
- ✅ 用户可以注册、登录
- ✅ 前后端联调成功
- ✅ Docker一键启动

---

### Phase 2: AI智能体基础验证 (Week 3-4) ⭐优先验证

**后端任务**
- [ ] 集成LangChain框架
- [ ] 配置OpenAI/Claude API
- [ ] 金融知识问答Prompt设计
- [ ] 实现基础对话接口 (支持流式响应)
- [ ] 对话历史管理
- [ ] 智能识别问题类型（知识问答 vs 股票分析）

**前端任务**
- [ ] AI对话页面UI
- [ ] 流式消息展示
- [ ] Markdown渲染
- [ ] 快捷问题模板（金融知识类）
- [ ] 对话历史显示

**交付物**
- ✅ 用户可以提问金融基础知识（如：什么是K线、MACD怎么看）
- ✅ AI自动识别并详细回答
- ✅ 流式响应体验流畅
- ✅ **验证AI集成可行性，为后续功能奠定基础**

---

### Phase 3: 自选股 + 行情展示 (Week 5-6)

**后端任务**
- [ ] 集成FinanceMCP SDK
- [ ] 自选股CRUD接口
- [ ] 实时行情接口 (单股+批量)
- [ ] K线数据接口
- [ ] WebSocket行情推送

**前端任务**
- [ ] 自选股管理页面
- [ ] 实时行情列表
- [ ] 股票详情页 (K线图表)
- [ ] Hive本地缓存自选股
- [ ] WebSocket行情订阅

**交付物**
- ✅ 用户可以添加自选股
- ✅ 实时查看行情（延迟<3秒）
- ✅ 查看K线和基本面数据

---

### Phase 4: AI智能体完整功能 (Week 7-9) ⭐核心

**后端任务**
- [ ] 股票分析Prompt优化
- [ ] 工具函数封装（与实时数据对接）
  - get_realtime_quote (实时行情)
  - get_kline_data (K线数据)
  - get_news (新闻快讯)
  - get_sentiment (舆情分析)
  - calculate_indicators (技术指标)
- [ ] 增强智能路由机制
  - 根据问题自动选择合适的工具组合
  - 多股对比分析能力
- [ ] 策略建议生成
- [ ] 风险评估模块

**前端任务**
- [ ] 优化AI对话交互
- [ ] 添加股票分析类快捷模板
  - 分析单只股票
  - 对比多只股票
  - 技术指标分析
- [ ] 展示数据来源和分析依据
- [ ] 风险提示高亮显示

**交付物**
- ✅ AI可以分析具体股票（基于实时数据）
- ✅ AI返回股票分析报告（含技术面、基本面）
- ✅ AI提供买卖建议（含风险提示）
- ✅ 支持多股对比分析

---

### Phase 5: 预警系统 (Week 10-11)

**后端任务**
- [ ] 预警规则引擎
- [ ] 异动识别算法
  - 涨跌停检测
  - 大单成交检测
  - 快速拉升/跳水检测
  - 突破/跌破关键价位
- [ ] WebSocket预警推送
- [ ] 预警历史记录

**前端任务**
- [ ] 预警规则设置页面
- [ ] 预警历史页面
- [ ] 本地通知 (Flutter Local Notifications)
- [ ] Windows桌面通知
- [ ] 预警角标显示

**交付物**
- ✅ 用户可以设置价格预警
- ✅ 系统自动检测异动并推送
- ✅ 桌面/手机收到通知

---

### Phase 6: 数据看板 + 优化 (Week 12-13)

**后端任务**
- [ ] 集成金十API (快讯)
- [ ] 集成mcp-query-table (选股/龙虎榜)
- [ ] 市场热点接口
- [ ] 板块资金流向接口
- [ ] 性能优化 (缓存/并发)

**前端任务**
- [ ] 首页数据看板
- [ ] 新闻快讯列表
- [ ] 市场热点展示
- [ ] 板块资金流向图表
- [ ] 性能优化 (懒加载/虚拟列表)

**交付物**
- ✅ 首页展示市场全景
- ✅ 实时新闻快讯
- ✅ 应用流畅度优化

---

### Phase 7: 测试 + 部署 (Week 14-15)

**测试任务**
- [ ] 单元测试 (后端关键逻辑)
- [ ] 集成测试 (API端到端)
- [ ] UI自动化测试 (Flutter integration test)
- [ ] 性能测试 (并发/响应时间)
- [ ] 安全测试 (SQL注入/XSS)

**部署任务**
- [ ] 生产环境配置
- [ ] CI/CD流水线
- [ ] 监控告警 (日志/性能)
- [ ] 文档编写
- [ ] 用户手册

**交付物**
- ✅ 测试覆盖率 >70%
- ✅ 生产环境稳定运行
- ✅ 完整文档交付

---

## 🔧 八、技术实现细节

### 8.1 LangChain智能体设计

```python
from langchain.agents import create_openai_functions_agent
from langchain.tools import Tool

# 工具定义
tools = [
    Tool(
        name="获取实时行情",
        func=get_realtime_quote,
        description="获取股票实时价格、涨跌幅、成交量等信息。输入格式：股票代码（如600519）"
    ),
    Tool(
        name="获取K线数据",
        func=get_kline_data,
        description="获取指定周期的K线数据。输入格式：股票代码,周期(1d/1w/1m)"
    ),
    Tool(
        name="计算技术指标",
        func=calculate_indicators,
        description="计算MACD、KDJ、RSI等技术指标。输入格式：股票代码,指标名称"
    ),
    Tool(
        name="获取新闻快讯",
        func=get_news,
        description="获取相关新闻和公告。输入格式：股票代码或关键词"
    ),
    Tool(
        name="分析舆情",
        func=get_sentiment,
        description="分析社交媒体舆情。输入格式：股票代码"
    )
]

# Prompt模板
system_prompt = """
你是一位专业的股票分析助手，具备以下能力：
1. 实时行情解读和技术分析
2. 技术指标分析（MACD、KDJ、RSI等）
3. 新闻舆情分析
4. 风险评估和策略建议
5. 金融基础知识解答（自动识别知识类问题并详细解答）

重要说明：
- 当用户询问股票分析问题时，使用工具获取实时数据进行分析
- 当用户询问金融知识问题（如"什么是K线"、"MACD怎么看"）时，直接用你的知识详细解答
- 自动识别问题类型，无需用户指定

回答要求：
- 使用中文
- 对于股票分析：客观理性，提供数据支撑，必须包含风险提示
- 对于知识问答：通俗易懂，结合实例，层次清晰
- 格式清晰，使用Markdown
"""
```

### 8.2 智能路由示例

```python
class StockAssistantAgent:
    """股票助手智能体"""
    
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-3.5-turbo")
        self.tools = self._init_tools()
        self.agent = create_openai_functions_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=self._get_system_prompt()
        )
    
    def _init_tools(self):
        """初始化工具（只用于股票分析）"""
        return [
            Tool(
                name="获取实时行情",
                func=get_realtime_quote,
                description="获取股票实时数据，用于分析具体股票"
            ),
            Tool(
                name="获取K线数据",
                func=get_kline_data,
                description="获取K线数据，用于技术分析"
            ),
            # ... 其他工具
        ]
    
    def chat(self, user_message: str, session_id: str) -> str:
        """
        处理用户消息
        智能体会自动判断：
        - 如果是股票分析问题，会调用工具获取数据
        - 如果是知识类问题，会直接用AI知识回答
        """
        response = self.agent.invoke({
            "input": user_message,
            "chat_history": self._get_history(session_id)
        })
        return response["output"]

# 使用示例
agent = StockAssistantAgent()

# 股票分析问题 - 会自动调用工具
agent.chat("分析一下比亚迪今天的走势", session_id="xxx")

# 知识类问题 - 不调用工具，直接用AI知识回答
agent.chat("什么是K线图？", session_id="xxx")
agent.chat("MACD金叉是什么意思？", session_id="xxx")
```

### 8.3 异动检测算法

```python
class AnomalyDetector:
    """异动检测器"""
    
    def detect_limit_up(self, quote):
        """涨停检测"""
        if quote['change_percent'] >= 9.9:
            return True, "涨停"
    
    def detect_large_order(self, quote):
        """大单检测"""
        if quote['big_order_volume'] > quote['avg_volume'] * 3:
            return True, f"大单流入 {quote['big_order_volume']}万"
    
    def detect_rapid_rise(self, kline):
        """快速拉升检测"""
        if kline[-1]['change_percent'] > 3 and \
           kline[-1]['volume'] > kline[-2]['volume'] * 2:
            return True, "快速拉升"
    
    def detect_breakout(self, quote, resistance):
        """突破检测"""
        if quote['price'] > resistance:
            return True, f"突破压力位 {resistance}"
```

### 8.4 WebSocket推送架构

```python
from fastapi import WebSocket

class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, user_id: str):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)
    
    async def broadcast_alert(self, user_id: str, alert: dict):
        """向指定用户推送预警"""
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                await connection.send_json(alert)

# 后台任务：轮询检测
async def monitor_task():
    while True:
        users = get_all_active_users()
        for user in users:
            rules = get_user_alert_rules(user.id)
            for rule in rules:
                if check_rule_triggered(rule):
                    alert = create_alert(rule)
                    await manager.broadcast_alert(user.id, alert)
        await asyncio.sleep(3)  # 每3秒检测一次
```

---

## 📦 九、部署方案

### 9.1 Docker Compose 配置

```yaml
version: '3.8'

services:
  # PostgreSQL数据库
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: stock_monitor
      POSTGRES_USER: admin
      POSTGRES_PASSWORD: your_password
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
  
  # Redis缓存（可选）
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
  
  # FastAPI后端
  backend:
    build: ./backend
    command: uvicorn main:app --host 0.0.0.0 --port 8000
    volumes:
      - ./backend:/app
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    environment:
      DATABASE_URL: postgresql://admin:your_password@db:5432/stock_monitor
      REDIS_URL: redis://redis:6379
  
  # Nginx反向代理（生产环境）
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - backend

volumes:
  postgres_data:
```

### 9.2 前端打包

```bash
# Windows桌面版
cd frontend
flutter build windows --release

# Android版
flutter build apk --release
```

---

## 📊 十、数据源配置

### 10.1 FinanceMCP (主力80%)
- **用途**：实时行情、K线、技术指标、财务数据
- **配置**：
```python
FINANCE_MCP_CONFIG = {
    "api_key": "your_api_key",
    "base_url": "https://api.financemcp.com",
    "timeout": 5,
    "rate_limit": 100  # 每分钟100次
}
```

### 10.2 金十API (快讯10%)
- **用途**：实时新闻快讯、财经日历
- **配置**：
```python
JINSHI_CONFIG = {
    "api_key": "your_api_key",
    "base_url": "https://api.jin10.com",
    "channels": ["flash", "calendar"]
}
```

### 10.3 mcp-query-table (选股5%)
- **用途**：选股器、龙虎榜、机构持仓
- **配置**：
```python
QUERY_TABLE_CONFIG = {
    "db_path": "./data/stock_data.db",
    "tables": ["dragon_tiger", "fund_holding"]
}
```

### 10.4 雪球MCP (舆情5%)
- **用途**：社交媒体舆情分析（可选）
- **配置**：
```python
XUEQIU_CONFIG = {
    "cookie": "your_cookie",
    "base_url": "https://xueqiu.com"
}
```

---

## 🎯 十一、里程碑与验收标准

### Milestone 1: AI能力验证版 (Week 4)
- ✅ 用户注册登录
- ✅ AI金融知识问答
- ✅ 流式对话体验
- ✅ **验证AI集成可行性**

### Milestone 2: MVP版本 (Week 9)
- ✅ 自选股管理
- ✅ 实时行情展示
- ✅ AI股票分析（基于实时数据）
- ✅ 策略建议和风险评估

### Milestone 3: 完整版 (Week 13)
- ✅ 异动预警
- ✅ 数据看板
- ✅ 新闻快讯
- ✅ 性能优化

### Milestone 4: 生产版 (Week 15)
- ✅ 测试覆盖
- ✅ 文档完善
- ✅ 生产部署

---

## 📝 十二、预留功能（V2版本）

以下功能当前不实现，仅预留接口和字段：

1. **RBAC权限系统** (`ENABLE_RBAC=False`)
   - 角色：FREE/VIP/PRO
   - 配额限制：API调用次数、自选股数量

2. **License授权** (`ENABLE_LICENSE=False`)
   - License Key验证
   - 到期时间管理

3. **订阅付费** (`ENABLE_SUBSCRIPTION=False`)
   - 订单系统
   - 支付集成

4. **本地部署模式** (`deploy_mode=local`)
   - SQLite数据库
   - 离线数据包

5. **策略回测**
   - 历史数据回测
   - 收益率计算

---

## 🔐 十三、安全考虑

1. **API安全**
   - JWT Token认证
   - HTTPS加密传输
   - SQL注入防护（ORM）
   - XSS防护（前端转义）

2. **数据安全**
   - 密码哈希存储
   - 敏感信息加密
   - 定期数据备份

3. **限流保护**
   - 用户级别限流
   - IP级别限流
   - 接口级别限流

---

## 📚 十四、参考文档

- [FastAPI官方文档](https://fastapi.tiangolo.com/)
- [Flutter官方文档](https://flutter.dev/docs)
- [LangChain文档](https://python.langchain.com/)
- [Riverpod文档](https://riverpod.dev/)
- FinanceMCP API文档（待补充）

---

## ✅ 十五、快捷命令

```bash
# 后端测试
backend-test: cd backend && pytest

# 前端运行
frontend-run: cd frontend && flutter run

# Docker启动
docker-up: docker-compose up -d

# Docker停止
docker-down: docker-compose down

# 数据库迁移
db-migrate: cd backend && alembic upgrade head

# 数据库回滚
db-rollback: cd backend && alembic downgrade -1
```

---

**项目启动日期**: 2025年11月30日  
**预计完成日期**: 2026年3月7日 (15周)  
**当前状态**: 📋 规划阶段

**调整说明**：
- ✅ **Phase 2 优先验证AI能力**，降低技术风险
- ✅ Phase 3-7 顺延，保持各阶段功能完整性


