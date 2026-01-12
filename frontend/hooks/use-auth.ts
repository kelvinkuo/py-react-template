import { useMutation, useQuery } from '@tanstack/react-query'
import { useUserStore } from '@/lib/stores/user-store'
import { login, fetchUserInfo } from '@/lib/api/user'
import type { LoginRequest } from '@/lib/api/types'
import { toast } from 'sonner'

export function useAuth() {
  const { setToken, setUserInfo, logout: storeLogout } = useUserStore()

  const loginMutation = useMutation({
    mutationFn: (payload: LoginRequest) => login(payload),
    onSuccess: (data: any) => {
      setToken(data.access_token)
      toast.success('登录成功')
    },
    onError: (error: Error) => {
      toast.error(error.message || '登录失败')
    },
  })

  const { data: userInfo, refetch: refetchUserInfo } = useQuery({
    queryKey: ['userInfo'],
    queryFn: fetchUserInfo,
    enabled: false,
  })

  const handleLogin = async (payload: LoginRequest) => {
    try {
      await loginMutation.mutateAsync(payload)
      const result: any = await refetchUserInfo()
      const data = result.data
      if (data) {
        setUserInfo(data)
      }
    } catch (error) {
      // 错误已在 mutation 的 onError 中处理
    }
  }

  const logout = () => {
    storeLogout()
    toast.success('已退出登录')
  }

  return {
    login: handleLogin,
    logout,
    isLoading: loginMutation.isPending,
    userInfo,
  }
}
