import axios from 'axios'
import { message } from 'antd'
import { useAuthStore } from '@/store/auth'

const client = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 请求拦截器
client.interceptors.request.use(
  (config) => {
    const token = useAuthStore.getState().token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
client.interceptors.response.use(
  (response) => {
    // 成功响应直接返回
    return response
  },
  async (error) => {
    const { response } = error

    if (!response) {
      // 网络错误
      message.error('网络连接失败，请检查网络')
      return Promise.reject(error)
    }

    const { status, data } = response

    // 优先使用后端统一错误响应格式
    const errorMessage = data?.message || data?.detail || '请求失败'
    const errorCode = data?.code

    // 根据错误码或状态码精确处理
    if (status === 401 || errorCode === 2000 || errorCode === 2001) {
      // 未授权或Token过期
      message.error(errorMessage)
      useAuthStore.getState().logout()
      
      // 延迟跳转，让用户看到提示
      await new Promise(resolve => setTimeout(resolve, 500))
      
      if (!window.location.pathname.includes('/login')) {
        window.location.href = '/login'
      }
    } else if (status === 403 || errorCode === 3000) {
      // 权限不足
      message.error(errorMessage)
    } else if (status === 404 || errorCode === 4000) {
      // 资源不存在
      message.error(errorMessage)
    } else if (status === 409 || (errorCode >= 5000 && errorCode < 6000)) {
      // 业务冲突错误
      message.warning(errorMessage)
    } else if (status === 422 || errorCode === 1001) {
      // 数据验证错误
      message.error(errorMessage)
    } else if (status === 500 || errorCode === 1000) {
      // 服务器错误
      message.error(errorMessage || '服务器错误，请稍后重试')
    } else if (status === 502 || status === 503) {
      // 服务不可用
      message.error('服务暂时不可用，请稍后重试')
    } else {
      // 其他错误
      message.error(errorMessage)
    }

    return Promise.reject(error)
  }
)

export default client

