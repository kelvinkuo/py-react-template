import { create } from 'zustand'
import type { UserProfile } from '../api/types'

interface UserState {
  token: string | null
  userInfo: UserProfile | null
  role: UserProfile['role'] | null
  setToken: (token: string) => void
  setUserInfo: (userInfo: UserProfile) => void
  logout: () => void
}

export const useUserStore = create<UserState>((set) => ({
  token: typeof window !== 'undefined' ? localStorage.getItem('token') : null,
  userInfo: null,
  role: null,
  setToken: (token: string) => {
    if (typeof window !== 'undefined') {
      localStorage.setItem('token', token)
    }
    set({ token })
  },
  setUserInfo: (userInfo: UserProfile) => {
    set({ userInfo, role: userInfo.role })
  },
  logout: () => {
    if (typeof window !== 'undefined') {
      localStorage.removeItem('token')
    }
    set({ token: null, userInfo: null, role: null })
  },
}))

