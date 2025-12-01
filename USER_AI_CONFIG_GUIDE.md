# 用户个人 AI 配置使用指南

## 📋 功能说明

现在每个用户可以配置自己的 OpenAI API Key 和 Base URL，防止 API 密钥泄露，同时支持使用不同的 AI 服务提供商。

## 🔑 主要特性

1. **个人配置优先**：用户配置的 API Key 和 Base URL 会优先使用
2. **系统默认兜底**：如果用户未配置，自动使用系统默认配置
3. **安全性**：每个用户的密钥独立存储，互不影响
4. **灵活性**：支持配置个人偏好的 AI 模型

## 🚀 使用方法

### 1. 数据库迁移（首次使用必须执行）

#### 本地环境（SQLite）

```bash
cd backend
python scripts/add_ai_config_fields.py
```

或者：

```bash
python -m backend.scripts.add_ai_config_fields
```

#### Docker 环境（PostgreSQL）

```bash
# 进入容器执行迁移
docker exec -it stock-monitor-backend python scripts/add_ai_config_fields.py
```

**📖 Docker 环境详细说明**：请参考 [Docker 用户配置指南](DOCKER_USER_CONFIG_GUIDE.md)

### 2. API 端点说明

#### 获取用户配置

```http
GET /api/user/config
Authorization: Bearer <access_token>
```

响应示例：

```json
{
  "user_id": "123e4567-e89b-12d3-a456-426614174000",
  "deploy_mode": "cloud",
  "push_enabled": true,
  "market_open_notify": true,
  "theme": "light",
  "openai_api_key": "sk-xxx...",
  "openai_base_url": "https://api.openai.com/v1",
  "openai_model": "gpt-4",
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

#### 更新用户配置

```http
PUT /api/user/config
Authorization: Bearer <access_token>
Content-Type: application/json

{
  "openai_api_key": "sk-your-api-key",
  "openai_base_url": "https://api.openai.com/v1",
  "openai_model": "gpt-4"
}
```

> 💡 **提示**：所有字段都是可选的，只需要传递要更新的字段即可。

#### 清除 AI 配置（恢复使用系统默认）

```http
DELETE /api/user/config/ai-credentials
Authorization: Bearer <access_token>
```

### 3. 前端集成示例

```typescript
// 获取用户配置
async function getUserConfig() {
  const response = await fetch('/api/user/config', {
    headers: {
      'Authorization': `Bearer ${accessToken}`
    }
  });
  return await response.json();
}

// 更新 AI 配置
async function updateAIConfig(apiKey: string, baseUrl: string, model?: string) {
  const response = await fetch('/api/user/config', {
    method: 'PUT',
    headers: {
      'Authorization': `Bearer ${accessToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      openai_api_key: apiKey,
      openai_base_url: baseUrl,
      openai_model: model
    })
  });
  return await response.json();
}

// 清除 AI 配置
async function clearAIConfig() {
  const response = await fetch('/api/user/config/ai-credentials', {
    method: 'DELETE',
    headers: {
      'Authorization': `Bearer ${accessToken}`
    }
  });
  return await response.json();
}
```

## 🔒 安全建议

1. **不要在前端代码中硬编码 API Key**
2. **使用 HTTPS 传输配置信息**
3. **定期更换 API Key**
4. **为每个用户使用独立的 API Key（推荐）**
5. **监控 API 使用量，防止滥用**

## 📊 配置优先级

AI 服务调用时的配置优先级如下：

1. **请求指定的模型** (ChatRequest.model)
2. **用户配置的模型** (UserConfig.openai_model)
3. **系统默认模型** (Settings.OPENAI_MODEL)

API Key 和 Base URL 的优先级：

1. **用户个人配置** (UserConfig.openai_api_key / openai_base_url)
2. **系统默认配置** (Settings.OPENAI_API_KEY / OPENAI_BASE_URL)

## 🛠️ 故障排查

### 问题：AI 对话失败

**可能原因**：
1. API Key 无效或过期
2. Base URL 配置错误
3. 账户余额不足

**解决方法**：
1. 检查 API Key 是否正确
2. 验证 Base URL 格式（应以 `/v1` 结尾）
3. 登录 AI 服务提供商后台检查账户状态

### 问题：配置更新后不生效

**可能原因**：
1. 缓存未刷新
2. 数据库未同步

**解决方法**：
1. 清除浏览器缓存
2. 重新登录
3. 检查后端日志

## 🎯 推荐配置

### OpenAI 官方

```json
{
  "openai_api_key": "sk-...",
  "openai_base_url": "https://api.openai.com/v1",
  "openai_model": "gpt-4"
}
```

### Azure OpenAI

```json
{
  "openai_api_key": "your-azure-key",
  "openai_base_url": "https://your-resource.openai.azure.com/v1",
  "openai_model": "gpt-4"
}
```

### 第三方代理（示例）

```json
{
  "openai_api_key": "sk-...",
  "openai_base_url": "https://api.huiaigc.com/v1",
  "openai_model": "gpt-5.1-thinking-all"
}
```

## 📝 注意事项

1. **API Key 格式**：通常以 `sk-` 开头
2. **Base URL 格式**：必须包含协议（http:// 或 https://），通常以 `/v1` 结尾
3. **模型名称**：确保提供商支持该模型
4. **配额限制**：注意 API 调用次数和 Token 使用量
5. **隐私保护**：API Key 不会在前端日志中显示

## 🔄 迁移说明

### 从系统配置迁移到用户配置

如果您之前使用的是系统全局配置，现在想让用户使用个人配置：

1. 每个用户访问 `/api/user/config` 获取当前配置
2. 通过 PUT 请求更新 `openai_api_key` 和 `openai_base_url`
3. 系统会自动优先使用用户配置

### 批量配置（管理员）

管理员可以通过数据库直接更新用户配置：

```sql
-- 为特定用户设置 API Key
UPDATE user_configs 
SET openai_api_key = 'sk-xxx', 
    openai_base_url = 'https://api.openai.com/v1'
WHERE user_id = '用户UUID';

-- 清除所有用户的个人配置（恢复使用系统默认）
UPDATE user_configs 
SET openai_api_key = NULL, 
    openai_base_url = NULL, 
    openai_model = NULL;
```

## 📮 技术支持

如有问题，请查看：
1. 后端日志：`backend/logs/`
2. API 文档：`http://localhost:8000/docs`
3. 数据库检查：`sqlite3 backend/stock_monitor.db`

