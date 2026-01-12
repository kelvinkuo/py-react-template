import axios from '@/lib/axios'
import type { LoginRequest, LoginResponse, UserProfile } from './types'

/**
 * 用户登录
 * 
 * 示例 API 调用，展示如何使用信封结构
 * 响应格式: { code: 200, data: { access_token, token_type }, msg: 'success' }
 * 验签逻辑在 lib/axios.ts 的响应拦截器中处理
 */
export const login = async (payload: LoginRequest): Promise<LoginResponse> => {
  return axios.post<LoginResponse>('/auth/login', payload) as any
}

/**
 * 获取用户信息
 */
export const fetchUserInfo = async (): Promise<UserProfile> => {
  return axios.get<UserProfile>('/user/profile') as any
}
