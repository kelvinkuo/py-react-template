// API 响应信封结构
export interface BaseResponse<T> {
  code: number
  data: T
  msg: string
}

// 用户相关类型
export interface UserProfile {
  id: string
  name: string
  avatar?: string
  email?: string
  role?: string
  roles?: string[]
}

export interface LoginRequest {
  username: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
}
