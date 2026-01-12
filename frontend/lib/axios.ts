import axios, { type AxiosError, type AxiosResponse, type InternalAxiosRequestConfig } from 'axios'

export interface BaseResponse<T> {
  code: number
  data: T
  msg: string
}

const SUCCESS_CODE = 200
const UNAUTHORIZED_CODE = 401

// 获取 API URL
// 开发模式：使用相对路径，由 Next.js rewrites 代理到后端
// 生产模式：使用环境变量或直接指定后端地址
const baseURL = process.env.NEXT_PUBLIC_API_URL || '/api/v1'

const instance = axios.create({
  baseURL,
  timeout: 10_000,
})

// 请求拦截器
instance.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 在客户端获取 token
    if (typeof window !== 'undefined') {
      const token = localStorage.getItem('token')
      if (token) {
        config.headers = config.headers ?? {}
        config.headers.Authorization = `Bearer ${token}`
      }
    }
    return config
  },
  (error: AxiosError) => Promise.reject(error),
)

// 响应拦截器
instance.interceptors.response.use(
  <T>(response: AxiosResponse<BaseResponse<T> | T>) => {
    // 检查是否是包装格式 {code, data, msg}
    if (
      response.data &&
      typeof response.data === 'object' &&
      'code' in response.data &&
      'data' in response.data &&
      'msg' in response.data &&
      typeof (response.data as BaseResponse<T>).code === 'number'
    ) {
      const { code, data, msg } = response.data as BaseResponse<T>

      if (code === UNAUTHORIZED_CODE) {
        // 处理未授权
        if (typeof window !== 'undefined') {
          localStorage.removeItem('token')
          // 跳转到首页（因为当前项目没有独立的登录页面）
          window.location.href = '/'
        }
        return Promise.reject(new Error(msg || '未授权'))
      }

      if (code && code !== SUCCESS_CODE) {
        return Promise.reject(new Error(msg || '请求错误'))
      }

      return data
    }

    // FastAPI 直接返回数据格式
    return response.data as T
  },
  (error: AxiosError<BaseResponse<unknown> | { detail?: string }>) => {
    const status = error.response?.status
    const responseData = error.response?.data

    // 优先检查 FastAPI 格式的 detail 字段
    let message: string | undefined
    if (responseData && typeof responseData === 'object') {
      if ('detail' in responseData && typeof responseData.detail === 'string') {
        message = responseData.detail
      } else if ('msg' in responseData && typeof responseData.msg === 'string') {
        message = responseData.msg
      }
    }

    if (!message) {
      message = error.message || '网络异常，请稍后重试'
    }

    // 处理 401 错误
    if (status === UNAUTHORIZED_CODE && typeof window !== 'undefined') {
      localStorage.removeItem('token')
      // 跳转到首页（因为当前项目没有独立的登录页面）
      if (window.location.pathname !== '/') {
        window.location.href = '/'
      }
    }

    return Promise.reject(new Error(message))
  },
)

export default instance

