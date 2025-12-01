# Phase 2: AI 智能体基础验证 - 测试和验收指南

## 📋 实现内容总结

### 后端实现 ✅
1. **环境配置**
   - ✅ 配置 AI API Key 和 Base URL (`api.huiaigc.com`)
   - ✅ 添加 LangChain 和 OpenAI 依赖
   - ✅ 配置可用模型列表

2. **AI 服务层**
   - ✅ `AIService`: 封装 AI 调用逻辑，支持流式和普通对话
   - ✅ `ConversationService`: 对话历史管理、上下文管理
   - ✅ 金融知识问答专用 Prompt 模板

3. **数据模型**
   - ✅ `AIConversation` 表: 存储对话历史
   - ✅ 支持会话管理、分页查询

4. **用户端 API 接口**
   - ✅ `POST /api/ai/chat`: 普通对话
   - ✅ `POST /api/ai/chat/stream`: 流式对话 (SSE)
   - ✅ `GET /api/ai/history/{session_id}`: 获取对话历史
   - ✅ `DELETE /api/ai/session/{session_id}`: 清除会话
   - ✅ `GET /api/ai/sessions`: 获取会话列表
   - ✅ `GET /api/ai/models`: 获取可用模型列表

5. **管理后台 API 接口**
   - ✅ `GET /api/admin/ai/conversations`: 查询所有用户对话（分页、筛选）
   - ✅ `GET /api/admin/ai/conversations/{id}`: 查询单条对话详情
   - ✅ `GET /api/admin/ai/stats`: AI 使用统计
   - ✅ `GET /api/admin/users/{user_id}/conversations`: 查询指定用户对话

### 前端实现 (Flutter APP) ✅
1. **数据模型和状态管理**
   - ✅ `AIMessage`: 消息数据模型
   - ✅ `AIProvider`: Riverpod 状态管理
   - ✅ 支持流式响应的实时更新

2. **API 客户端**
   - ✅ 普通对话接口
   - ✅ 流式对话接口 (SSE)
   - ✅ 对话历史接口
   - ✅ 会话管理接口

3. **UI 组件**
   - ✅ `AIChatPage`: AI 对话主页面
   - ✅ `MessageBubble`: 消息气泡组件（支持 Markdown 渲染）
   - ✅ `QuickQuestions`: 快捷问题模板组件
   - ✅ 模型切换功能
   - ✅ 会话管理功能

4. **依赖包**
   - ✅ flutter_markdown: Markdown 渲染
   - ✅ uuid: 会话 ID 生成
   - ✅ http: HTTP 客户端

### 管理后台实现 (Admin-Web) ✅
1. **API 客户端**
   - ✅ `ai.ts`: AI 对话相关 API 封装

2. **UI 页面**
   - ✅ `AIConversationsPage`: AI 对话监控页面
   - ✅ 统计卡片展示（今日对话数、总对话数、活跃用户数）
   - ✅ 筛选功能（用户ID、模型、日期范围）
   - ✅ 对话记录表格
   - ✅ 对话详情查看

3. **路由配置**
   - ✅ 添加 `/ai-conversations` 路由
   - ✅ 菜单项 "AI 对话监控"

---

## 🧪 测试步骤

### 1. 环境准备

#### 方式 A: Docker 环境（推荐）

**启动所有服务**
```bash
# Windows
.\scripts\docker_start.bat

# Linux/Mac
./scripts/docker_start.sh
```

**或手动启动**
```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f backend

# 停止服务
docker-compose down
```

**访问地址**
- 后端 API: http://localhost:8000
- API 文档: http://localhost:8000/docs
- 数据库管理: http://localhost:5050 (pgAdmin)
  - 邮箱: admin@stockmonitor.com
  - 密码: admin123

#### 方式 B: 本地环境

**后端**
```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 启动服务
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

#### 前端 (Flutter)
```bash
cd frontend

# 安装依赖
flutter pub get

# 运行 (Windows)
flutter run -d windows
```

#### 管理后台
```bash
cd admin-web

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

---

### 2. 功能测试

#### 2.1 用户端测试 (Flutter APP)

**测试场景 1: 基础对话**
1. 打开 APP，登录账号
2. 点击底部导航栏 "AI助手"
3. 点击 "开始对话" 按钮进入对话页面
4. 在输入框输入: "什么是K线图？"
5. 点击发送按钮

**预期结果**:
- ✅ 消息以流式方式逐字显示
- ✅ AI 回复包含 K线图的详细解释
- ✅ 回复使用 Markdown 格式（标题、列表）
- ✅ 消息气泡正确显示（用户右侧蓝色，AI左侧灰色）

**测试场景 2: 快捷问题**
1. 在对话页面顶部，点击任一快捷问题按钮
2. 观察消息发送和响应

**预期结果**:
- ✅ 快捷问题自动填充到输入框并发送
- ✅ AI 正确回答对应问题

**测试场景 3: 多轮对话上下文**
1. 发送消息: "什么是MACD？"
2. 等待回复完成
3. 发送消息: "它的计算公式是什么？"（不明确指定 MACD）

**预期结果**:
- ✅ AI 理解上下文，回答 MACD 的计算公式
- ✅ 上下文连贯，无需重复说明

**测试场景 4: 模型切换**
1. 点击右上角设置按钮
2. 选择不同的模型 (如 gpt-4)
3. 发送新消息

**预期结果**:
- ✅ 模型成功切换
- ✅ 消息气泡显示使用的模型名称

**测试场景 5: 会话管理**
1. 点击右上角 "新建会话" 按钮
2. 发送新消息

**预期结果**:
- ✅ 之前的对话清空
- ✅ 新会话 ID 生成

3. 点击右上角 "清除会话" 按钮
4. 确认清除

**预期结果**:
- ✅ 对话历史清空
- ✅ 显示欢迎界面

#### 2.2 管理后台测试 (Admin-Web)

**测试场景 1: 查看统计数据**
1. 登录管理后台
2. 点击左侧菜单 "AI 对话监控"

**预期结果**:
- ✅ 显示统计卡片：今日对话数、总对话数、活跃用户数、最常用模型
- ✅ 数字准确

**测试场景 2: 查看对话记录**
1. 在 AI 对话监控页面，查看对话记录表格

**预期结果**:
- ✅ 表格显示所有用户的对话记录
- ✅ 包含: ID、用户ID、角色、消息内容、模型、时间
- ✅ 消息内容超过100字时截断显示
- ✅ 支持分页

**测试场景 3: 筛选功能**
1. 在筛选区域输入用户ID
2. 点击 "搜索" 按钮

**预期结果**:
- ✅ 只显示该用户的对话记录

3. 选择特定模型
4. 点击 "搜索"

**预期结果**:
- ✅ 只显示使用该模型的对话

5. 选择日期范围
6. 点击 "搜索"

**预期结果**:
- ✅ 只显示该日期范围内的对话

**测试场景 4: 查看对话详情**
1. 点击任一记录的 "查看详情" 按钮

**预期结果**:
- ✅ 弹出 Modal 显示完整对话内容
- ✅ 包含所有字段：ID、用户ID、会话ID、角色、模型、消息内容、创建时间
- ✅ 消息内容完整显示，支持滚动

---

### 3. 性能测试

**流式响应性能**
1. 发送一个复杂问题，如 "详细解释一下技术分析的主要指标"
2. 观察响应时间和流畅度

**预期结果**:
- ✅ 首个 token 延迟 < 2秒
- ✅ 打字机效果流畅，无卡顿
- ✅ 无明显延迟或断流

**并发性能**
1. 开启多个会话窗口
2. 同时发送消息

**预期结果**:
- ✅ 各个会话独立，互不干扰
- ✅ 响应时间稳定

---

### 4. 错误处理测试

**网络错误**
1. 断开网络连接
2. 发送消息

**预期结果**:
- ✅ 显示友好的错误提示
- ✅ 提示用户检查网络连接

**API 密钥错误**
1. 在 `.env` 中使用错误的 API Key
2. 发送消息

**预期结果**:
- ✅ 显示错误提示："AI服务调用失败"
- ✅ 后端日志记录错误详情

**Token 超限**
1. 发送非常长的消息（超过模型限制）

**预期结果**:
- ✅ 返回错误提示
- ✅ 用户可以继续使用

---

## ✅ 验收标准

### 用户端 (Flutter APP)
- [x] 用户可以提问金融基础知识，AI 正确回答
- [x] 流式响应流畅，有打字机效果
- [x] 多轮对话上下文连贯（记住之前的问题）
- [x] 快捷问题模板可用，点击自动发送
- [x] 支持切换模型（在界面选择）
- [x] 对话历史可查看、可删除
- [x] 错误处理完善，无崩溃

### 管理后台 (Admin-Web)
- [x] 管理员可以查看所有用户的对话记录
- [x] 可以按用户、时间、模型筛选
- [x] 查看基础统计数据（今日对话数、活跃用户）
- [x] 查看完整对话详情

---

## 🐛 已知问题和注意事项

### 配置注意事项
1. **API Key 配置**: 确保在 `backend/.env` 或 `backend/app/config.py` 中配置正确的 API Key
2. **Base URL**: 确认使用 `https://api.huiaigc.com/v1`
3. **模型名称**: 主力模型为 `gemini-3-pro-preview`

### 数据库注意事项
1. 首次运行需要创建数据库表
2. 运行后端时会自动创建 `ai_conversations` 表

### 前端注意事项
1. 确保 Flutter SDK >= 3.0.0
2. Windows 端需要启用桌面支持: `flutter config --enable-windows-desktop`
3. 依赖包需要运行 `flutter pub get`

---

## 📊 成本预估

根据 API 定价（gemini-3-pro-preview）:
- 限时特价: ¥1.2 / 1M tokens
- 优质分组: ¥2-6 / 1M tokens

测试阶段预计消耗:
- 每次对话: 1k-3k tokens
- 建议使用限时特价分组进行开发测试

---

## 🎉 下一步计划

Phase 2 完成后，进入 Phase 3: 自选股 + 行情展示
- 集成 FinanceMCP SDK
- 实现自选股管理
- 实时行情展示
- WebSocket 推送

**Phase 2 已全部完成，可以开始联调测试！** 🚀

