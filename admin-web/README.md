# 股票智能盯盘助手 - 管理后台

基于 React + Ant Design 的现代化管理后台系统

## 技术栈

- ⚛️ **React 18** - UI 框架
- 📘 **TypeScript** - 类型安全
- ⚡ **Vite** - 极速构建工具
- 🎨 **Ant Design 5** - 企业级 UI 组件库
- 🔄 **React Query** - 数据获取和缓存
- 🐻 **Zustand** - 轻量级状态管理
- 🚦 **React Router v6** - 路由管理
- 📡 **Axios** - HTTP 客户端

## 功能模块

### ✅ 已实现

- 🔐 **用户认证**
  - 管理员登录
  - Token 自动刷新
  - 权限验证

- 👥 **用户管理**
  - 用户列表（分页、搜索、筛选）
  - 用户详情
  - 编辑用户信息
  - 设为管理员/取消管理员
  - 启用/禁用用户

- 📊 **数据统计**
  - 总用户数
  - 活跃用户数
  - 新增用户趋势
  - 用户角色分布

- ⚙️ **系统设置**
  - 基础配置
  - 功能开关
  - 系统信息

### 🚧 待实现（Phase 2+）

- 📈 **监控看板**
  - 实时数据监控
  - 系统性能指标
  - 错误日志查看

- 🔔 **通知管理**
  - 推送通知设置
  - 邮件模板管理

- 📦 **数据管理**
  - 数据备份
  - 数据导入导出

## 快速开始

### 前置要求

- Node.js >= 16
- npm 或 yarn
- 后端 API 运行在 `http://localhost:8000`

### 安装依赖

```bash
cd admin-web
npm install
```

### 开发模式

```bash
npm run dev
```

访问: http://localhost:3000 （如端口被占用会自动切换）

### 构建生产版本

```bash
npm run build
```

构建产物在 `dist/` 目录

### 预览生产版本

```bash
npm run preview
```

## 项目结构

```
admin-web/
├── src/
│   ├── api/              # API 接口
│   │   ├── client.ts     # Axios 配置
│   │   ├── auth.ts       # 认证 API
│   │   └── users.ts      # 用户管理 API
│   ├── components/       # 通用组件
│   │   └── Layout/       # 布局组件
│   ├── pages/            # 页面组件
│   │   ├── Login/        # 登录页
│   │   ├── Dashboard/    # 控制台
│   │   ├── UserList/     # 用户列表
│   │   ├── UserDetail/   # 用户详情
│   │   └── SystemSettings/ # 系统设置
│   ├── routes/           # 路由配置
│   ├── store/            # 状态管理
│   │   └── auth.ts       # 认证状态
│   ├── App.tsx           # 根组件
│   └── main.tsx          # 入口文件
├── public/               # 静态资源
├── index.html            # HTML 模板
├── vite.config.ts        # Vite 配置
├── tsconfig.json         # TypeScript 配置
└── package.json          # 项目配置

## 配置说明

### API 代理配置

编辑 `vite.config.ts`:

```typescript
server: {
  port: 3000,
  proxy: {
    '/api': {
      target: 'http://localhost:8000',  // 后端 API 地址
      changeOrigin: true,
    },
  },
}
```

### 路径别名

项目配置了 `@` 别名指向 `src/` 目录：

```typescript
import { something } from '@/api/users'
```

## 默认登录账号

使用后端创建的管理员账号登录：

```
邮箱: admin@stockmonitor.com
密码: (需要先通过后端创建)
```

### 创建管理员账号

1. **方法1：通过前端注册后升级**

```bash
# 在后端容器中执行
docker exec -it stock-monitor-backend python -m scripts.make_admin --email your@email.com
```

2. **方法2：通过 API 注册**

访问 http://localhost:8000/docs，使用注册接口创建账号

## API 接口

### 认证相关

- `POST /api/auth/register` - 注册用户
- `POST /api/auth/login` - 登录
- `GET /api/auth/me` - 获取当前用户信息
- `POST /api/auth/logout` - 登出

### 用户管理

- `GET /api/users` - 获取用户列表
- `GET /api/users/:id` - 获取用户详情
- `PATCH /api/users/:id` - 更新用户信息
- `DELETE /api/users/:id` - 删除用户

## 开发指南

### 添加新页面

1. 在 `src/pages/` 创建新目录
2. 实现页面组件
3. 在 `src/routes/index.tsx` 添加路由

### 添加新 API

1. 在 `src/api/` 创建新文件
2. 定义 API 函数
3. 使用 React Query 调用

示例：

```typescript
// src/api/stocks.ts
import client from './client'

export const getStockList = () => {
  return client.get('/stocks')
}

// 在组件中使用
import { useQuery } from 'react-query'
import { getStockList } from '@/api/stocks'

const { data, isLoading } = useQuery('stocks', getStockList)
```

### 状态管理

使用 Zustand 管理全局状态：

```typescript
// src/store/example.ts
import create from 'zustand'

interface ExampleStore {
  count: number
  increment: () => void
}

export const useExampleStore = create<ExampleStore>((set) => ({
  count: 0,
  increment: () => set((state) => ({ count: state.count + 1 })),
}))

// 在组件中使用
const count = useExampleStore((state) => state.count)
const increment = useExampleStore((state) => state.increment)
```

## 样式规范

- 使用 Ant Design 组件样式
- 局部样式使用 CSS Modules 或内联样式
- 全局样式在 `src/index.css`

## 环境变量

创建 `.env.local` 文件（不会被提交到 Git）：

```env
VITE_API_BASE_URL=http://localhost:8000
```

在代码中使用：

```typescript
const apiUrl = import.meta.env.VITE_API_BASE_URL
```

## 部署

### Docker 部署

项目包含 `Dockerfile` 和 `nginx.conf`：

```bash
# 构建镜像
docker build -t stock-monitor-admin .

# 运行容器
docker run -p 80:80 stock-monitor-admin
```

### 静态文件部署

构建后将 `dist/` 目录部署到静态文件服务器（Nginx、Apache 等）

Nginx 配置示例：

```nginx
server {
  listen 80;
  server_name admin.example.com;
  
  root /path/to/dist;
  index index.html;
  
  location / {
    try_files $uri $uri/ /index.html;
  }
  
  location /api {
    proxy_pass http://backend:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
  }
}
```

## 故障排查

### 端口被占用

```bash
# Windows
netstat -ano | findstr :3000

# 修改端口（vite.config.ts）
server: {
  port: 3001,  // 改为其他端口
}
```

### API 请求失败

1. 检查后端是否运行：`docker ps`
2. 检查后端地址：`vite.config.ts` 的 proxy 配置
3. 查看浏览器控制台的网络请求

### 热更新不生效

```bash
# 清除缓存并重启
rm -rf node_modules/.vite
npm run dev
```

## 相关链接

- [React 文档](https://react.dev/)
- [Ant Design 文档](https://ant.design/)
- [Vite 文档](https://vitejs.dev/)
- [React Query 文档](https://tanstack.com/query/latest)
- [Zustand 文档](https://github.com/pmndrs/zustand)

## License

MIT
