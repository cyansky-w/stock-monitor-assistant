# 错误处理优化 - 测试指南

## 📋 优化内容总结

本次优化完成了前后端统一的错误处理体系：

### ✅ 后端改进
- ✅ 创建统一异常定义系统 (`exceptions.py`)
- ✅ 创建全局异常处理器 (`exception_handlers.py`)
- ✅ 注册全局异常处理器到 FastAPI
- ✅ 改造 API 接口使用新异常系统
- ✅ 统一错误响应格式（包含 success、code、message、details）

### ✅ Flutter 前端改进
- ✅ 创建错误处理工具类 (`error_handler.dart`)
- ✅ 完善 ApiClient 拦截器（401自动跳转、错误Toast提示）
- ✅ 配置全局导航键
- ✅ 优化 AuthProvider（成功提示、移除冗余错误处理）

### ✅ React 管理后台改进
- ✅ 优化 axios 响应拦截器
- ✅ 根据错误码精确处理
- ✅ 延迟跳转提升体验

---

## 🧪 测试场景清单

### **一、后端测试**

#### 1.1 启动后端服务

```bash
cd backend
# 如果使用 Docker
docker-compose up backend

# 或本地运行
uvicorn main:app --reload
```

访问 http://localhost:8000/docs 查看 Swagger 文档。

#### 1.2 测试统一错误响应

**测试 404 错误**
```bash
curl -X GET http://localhost:8000/api/admin/users/00000000-0000-0000-0000-000000000000 \
  -H "Authorization: Bearer invalid_token"
```

**预期响应**：
```json
{
  "success": false,
  "code": 4001,
  "message": "用户不存在",
  "details": null
}
```

**测试 401 错误**
```bash
curl -X GET http://localhost:8000/api/auth/me
```

**预期响应**：
```json
{
  "success": false,
  "code": 2000,
  "message": "未授权访问",
  "details": null
}
```

**测试数据验证错误**
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "invalid", "password": "123"}'
```

**预期响应**：
```json
{
  "success": false,
  "code": 1001,
  "message": "email: value is not a valid email address",
  "details": [...]
}
```

---

### **二、Flutter 前端测试**

#### 2.1 启动 Flutter 应用

```bash
cd frontend
flutter pub get
flutter run -d windows  # Windows桌面版
# 或
flutter run -d chrome   # Web版测试
```

#### 2.2 测试错误提示场景

| 测试场景 | 操作步骤 | 预期结果 |
|---------|---------|---------|
| **登录失败** | 1. 输入错误的邮箱/密码<br>2. 点击登录 | ✅ 显示红色Toast："邮箱或密码错误" |
| **注册邮箱重复** | 1. 使用已存在的邮箱注册<br>2. 点击注册 | ✅ 显示红色Toast："该邮箱已被注册" |
| **网络错误** | 1. 关闭后端服务<br>2. 尝试登录 | ✅ 显示红色Toast："无法连接到服务器，请检查网络" |
| **登录成功** | 1. 输入正确的邮箱/密码<br>2. 点击登录 | ✅ 显示绿色Toast："登录成功！"<br>✅ 跳转到首页 |
| **注册成功** | 1. 使用新邮箱注册<br>2. 点击注册 | ✅ 显示绿色Toast："注册成功！请登录" |
| **Token过期** | 1. 手动删除后端数据库中的用户<br>2. 刷新页面或访问需要认证的接口 | ✅ 显示红色Toast："登录已过期，请重新登录"<br>✅ 延迟500ms后自动跳转到登录页 |
| **退出登录** | 1. 在首页点击退出<br>2. 观察提示 | ✅ 显示绿色Toast："已退出登录"<br>✅ 跳转到登录页 |

#### 2.3 测试详细步骤

**场景1：测试登录失败提示**

1. 启动 Flutter 应用
2. 在登录页输入：
   - 邮箱：`test@example.com`
   - 密码：`wrongpassword`
3. 点击"登录"按钮
4. **检查点**：
   - ✅ 页面底部出现红色悬浮Toast
   - ✅ 提示内容："邮箱或密码错误"
   - ✅ Toast 3秒后自动消失
   - ✅ 不跳转页面

**场景2：测试网络错误提示**

1. 停止后端服务：`docker-compose stop backend`
2. 在 Flutter 应用中尝试登录
3. **检查点**：
   - ✅ 出现红色Toast："无法连接到服务器，请检查网络"
   - ✅ 不会崩溃

**场景3：测试登录成功**

1. 确保后端服务运行
2. 使用正确的凭证登录
3. **检查点**：
   - ✅ 出现绿色Toast："登录成功！"
   - ✅ 自动跳转到首页

---

### **三、React 管理后台测试**

#### 3.1 启动管理后台

```bash
cd admin-web
npm install
npm run dev
```

访问 http://localhost:5173

#### 3.2 测试错误提示场景

| 测试场景 | 操作步骤 | 预期结果 |
|---------|---------|---------|
| **登录失败** | 输入错误凭证登录 | ✅ Ant Design Message 提示错误 |
| **Token过期** | 手动清除 localStorage Token<br>访问用户列表页 | ✅ 提示"登录已过期"<br>✅ 延迟500ms跳转登录页 |
| **权限不足** | 非管理员访问管理接口 | ✅ 提示"权限不足" |
| **删除自己** | 管理员尝试删除自己的账号 | ✅ 提示"不能删除自己的账号" |
| **用户不存在** | 访问不存在的用户ID | ✅ 提示"用户不存在" |

---

## 🔍 调试技巧

### **查看后端日志**

```bash
# Docker 方式
docker-compose logs -f backend

# 本地运行方式
# 日志会直接输出到控制台
```

**日志示例**：
```
2025-12-01 10:30:45 - WARNING - 业务异常 [4001]: 用户不存在 - Path: /api/admin/users/xxx - Method: GET
```

### **查看 Flutter 网络请求**

Flutter 已配置 `LogInterceptor`，所有请求会打印到控制台：

```
*** Request ***
uri: http://localhost:8000/api/auth/login
method: POST
headers:
  content-type: application/json
data: {username: test@example.com, password: ***}

*** Response ***
statusCode: 400
data: {"success": false, "code": 2003, "message": "邮箱或密码错误"}
```

### **查看 React 网络请求**

打开浏览器开发者工具 → Network 标签查看请求详情。

---

## ✅ 验收标准

### **后端**
- ✅ 所有异常返回统一格式 `{success, code, message, details}`
- ✅ 错误码正确对应错误类型
- ✅ 未捕获异常不暴露内部信息
- ✅ 数据验证错误包含字段信息

### **Flutter 前端**
- ✅ 所有接口错误都有 Toast 提示
- ✅ 401 自动跳转登录页
- ✅ 成功操作有绿色提示
- ✅ 错误信息清晰易懂（中文）
- ✅ 网络错误友好提示

### **React 管理后台**
- ✅ 错误提示使用 Ant Design Message
- ✅ 根据错误码区分提示样式（error/warning）
- ✅ 401 延迟跳转避免提示看不到

---

## 🐛 常见问题

### **Q1: Toast 不显示？**

**Flutter**：检查是否正确配置了 `navigatorKey`：
```dart
// lib/router/app_router.dart
return GoRouter(
  navigatorKey: navigatorKey, // ← 确保这行存在
  // ...
);
```

### **Q2: 401 不跳转登录页？**

**Flutter**：检查路由配置，确保有 `/login` 路由。

**React**：检查 localStorage 是否正确清除了 token。

### **Q3: 错误信息是英文的？**

检查后端响应：
- 如果 `data.message` 存在，应该是中文
- 如果是 `data.detail`，可能是 FastAPI-Users 的默认错误，需要在 `ErrorHandler` 中翻译

### **Q4: 报错 "navigatorKey.currentContext is null"？**

这是正常的，在应用刚启动时 context 可能为空。`ErrorHandler.showError()` 已经做了空值检查。

---

## 📝 下一步建议

1. **添加更多业务异常类**
   - 根据实际业务需求，在 `backend/app/utils/exceptions.py` 中添加
   - 例如：`StockQuotaExceededException`、`WatchlistLimitException` 等

2. **完善错误码文档**
   - 在 API 文档中说明各个错误码的含义
   - 供前端开发者参考

3. **添加错误日志上报**
   - 集成 Sentry 进行生产环境错误追踪
   - 记录用户操作路径，方便复现问题

4. **优化用户体验**
   - 对于频繁的操作，可以添加防抖
   - 对于长时间请求，显示 Loading 状态

5. **国际化支持（可选）**
   - 如果未来需要支持多语言，可以引入 i18n
   - 但目前针对国内用户，直接中文即可

---

## 🎉 测试完成后

如果所有测试通过，说明错误处理优化已成功完成！

**已改进的文件清单**：

**后端**：
- ✅ `backend/app/utils/exceptions.py` (新建)
- ✅ `backend/app/utils/exception_handlers.py` (新建)
- ✅ `backend/main.py` (修改)
- ✅ `backend/app/api/admin.py` (修改)

**Flutter**：
- ✅ `frontend/lib/utils/error_handler.dart` (新建)
- ✅ `frontend/lib/services/api_client.dart` (修改)
- ✅ `frontend/lib/router/app_router.dart` (修改)
- ✅ `frontend/lib/providers/auth_provider.dart` (修改)
- ✅ `frontend/lib/main.dart` (修改)

**React**：
- ✅ `admin-web/src/api/client.ts` (修改)

现在你的应用拥有了完善的错误处理体系！🎊

