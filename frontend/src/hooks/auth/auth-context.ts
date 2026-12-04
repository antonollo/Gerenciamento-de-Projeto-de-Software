import { createContext } from 'react'
import type { ApiError } from '@/types/api'
import type { LoginRequest, RegisterRequest, User } from '@/types/auth'

export type AuthStatus = 'restoring' | 'authenticated' | 'anonymous' | 'offline'

export interface AuthContextValue {
  status: AuthStatus
  user: User | null
  /** Erro ao restaurar a sessão salva (ex.: servidor fora do ar). */
  restoreError: ApiError | null
  login: (payload: LoginRequest) => Promise<User>
  register: (payload: RegisterRequest) => Promise<User>
  logout: () => void
  retryRestore: () => void
}

export const AuthContext = createContext<AuthContextValue | null>(null)
