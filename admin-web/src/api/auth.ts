import client from './client'

export interface LoginParams {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
}

export const authApi = {
  // 登录
  login: (data: LoginParams) =>
    client.post<LoginResponse>('/auth/login', new URLSearchParams(data), {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }),

  // 获取当前用户信息
  getMe: () => client.get('/auth/me'),

  // 登出
  logout: () => client.post('/auth/logout'),
}

