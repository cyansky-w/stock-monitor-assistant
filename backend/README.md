# 股票智能盯盘助手 - 后端

基于FastAPI的后端服务。

## 快速开始

### 安装依赖

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件配置数据库等信息
```

### 运行数据库迁移

```bash
alembic upgrade head
```

### 启动服务

```bash
uvicorn main:app --reload
```

访问 http://localhost:8000/docs 查看API文档。

## 目录结构

```
backend/
├── app/
│   ├── api/              # API路由
│   ├── models/           # 数据模型
│   ├── services/         # 业务逻辑
│   ├── agents/           # AI智能体（预留）
│   ├── data_sources/     # 数据源适配器（预留）
│   ├── utils/            # 工具函数
│   └── config.py         # 配置文件
├── tests/                # 测试文件
├── requirements.txt      # 依赖清单
├── .env.example          # 环境变量示例
└── main.py              # 入口文件
```

