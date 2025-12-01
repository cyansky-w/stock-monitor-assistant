/**
 * AI 对话相关 API
 */
import client from './client';

export interface AIConversation {
  id: number;
  user_id: string;
  session_id: string;
  role: string;
  content: string;
  model: string | null;
  created_at: string;
}

export interface AIConversationListResponse {
  total: number;
  conversations: AIConversation[];
}

export interface AIStats {
  today_conversations: number;
  total_conversations: number;
  active_users_today: number;
  popular_models: Array<{ model: string; count: number }>;
}

/**
 * 获取所有用户的 AI 对话记录
 */
export async function getAIConversations(params?: {
  skip?: number;
  limit?: number;
  user_id?: string;
  model?: string;
  start_date?: string;
  end_date?: string;
}): Promise<AIConversationListResponse> {
  const response = await client.get('/api/admin/ai/conversations', { params });
  return response.data;
}

/**
 * 获取单条对话详情
 */
export async function getAIConversation(conversationId: number): Promise<AIConversation> {
  const response = await client.get(`/api/admin/ai/conversations/${conversationId}`);
  return response.data;
}

/**
 * 获取 AI 使用统计
 */
export async function getAIStats(): Promise<AIStats> {
  const response = await client.get('/api/admin/ai/stats');
  return response.data;
}

/**
 * 获取指定用户的 AI 对话记录
 */
export async function getUserAIConversations(
  userId: string,
  params?: {
    skip?: number;
    limit?: number;
  }
): Promise<AIConversationListResponse> {
  const response = await client.get(`/api/admin/users/${userId}/conversations`, { params });
  return response.data;
}

