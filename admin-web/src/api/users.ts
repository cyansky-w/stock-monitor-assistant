import client from './client'

export interface User {
  id: string
  email: string
  username: string | null
  role: string
  is_active: boolean
  is_superuser: boolean
  is_verified: boolean
  license_key: string | null
  subscription_end: string | null
  created_at: string
  updated_at: string
}

export interface UserListResponse {
  total: number
  users: User[]
}

export interface UserUpdateRequest {
  username?: string
  role?: string
  is_active?: boolean
  is_superuser?: boolean
  is_verified?: boolean
  license_key?: string | null
  subscription_end?: string | null
}

export interface StatsResponse {
  total_users: number
  active_users: number
  admin_users: number
  free_users: number
  pro_users: number
}

export const usersApi = {
  // 获取用户列表
  getUsers: (params?: {
    skip?: number
    limit?: number
    search?: string
    role?: string
    is_active?: boolean
  }) => client.get<UserListResponse>('/admin/users', { params }),

  // 获取用户详情
  getUser: (id: string) => client.get<User>(`/admin/users/${id}`),

  // 更新用户
  updateUser: (id: string, data: UserUpdateRequest) =>
    client.patch<User>(`/admin/users/${id}`, data),

  // 删除用户
  deleteUser: (id: string) => client.delete(`/admin/users/${id}`),

  // 获取统计信息
  getStats: () => client.get<StatsResponse>('/admin/stats'),
}
