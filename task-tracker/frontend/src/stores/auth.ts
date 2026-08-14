import { defineStore } from 'pinia'
import { api } from '../lib/api'
import type { User } from '../types'

interface TokenResponse {
  access_token: string
  token_type: string
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: null as User | null,
    token: localStorage.getItem('task-tracker-token'),
  }),
  actions: {
    async authenticate(username: string, password: string, register = false) {
      const result = await api<TokenResponse>(register ? '/auth/register' : '/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username, password }),
      })
      this.token = result.access_token
      localStorage.setItem('task-tracker-token', result.access_token)
      await this.loadUser()
    },
    async loadUser() {
      if (!this.token) return false
      try {
        this.user = await api<User>('/auth/me')
        return true
      } catch {
        this.logout()
        return false
      }
    },
    logout() {
      this.token = null
      this.user = null
      localStorage.removeItem('task-tracker-token')
    },
  },
})
