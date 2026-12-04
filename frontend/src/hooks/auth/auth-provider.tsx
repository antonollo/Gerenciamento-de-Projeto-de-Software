import { useCallback, useEffect, useMemo, useState, type ReactNode } from 'react'
import { UNAUTHORIZED_EVENT } from '@/services/client/api'
import { normalizeApiError } from '@/services/client/errors'
import { tokenStorage } from '@/services/client/token-storage'
import { authService } from '@/services/endpoints/auth'
import type { ApiError } from '@/types/api'
import type { LoginRequest, RegisterRequest, User } from '@/types/auth'
import { AuthContext, type AuthContextValue, type AuthStatus } from './auth-context'

export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthStatus>(() => (tokenStorage.get() ? 'restoring' : 'anonymous'))
  const [user, setUser] = useState<User | null>(null)
  const [restoreError, setRestoreError] = useState<ApiError | null>(null)
  const [restoreAttempt, setRestoreAttempt] = useState(0)

  // US03: ao recarregar a página, valida o token salvo em GET /auth/me.
  useEffect(() => {
    if (!tokenStorage.get()) return

    let cancelled = false
    authService
      .me()
      .then((current) => {
        if (cancelled) return
        setUser(current)
        setRestoreError(null)
        setStatus('authenticated')
      })
      .catch((error: unknown) => {
        if (cancelled) return
        const apiError = normalizeApiError(error)
        if (apiError.status === 401) {
          tokenStorage.clear()
          setUser(null)
          setStatus('anonymous')
        } else {
          // Sem conexão: mantém o token e permite tentar de novo.
          setRestoreError(apiError)
          setStatus('offline')
        }
      })

    return () => {
      cancelled = true
    }
  }, [restoreAttempt])

  useEffect(() => {
    const handleUnauthorized = () => {
      setUser(null)
      setStatus('anonymous')
    }
    window.addEventListener(UNAUTHORIZED_EVENT, handleUnauthorized)
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, handleUnauthorized)
  }, [])

  const login = useCallback(async (payload: LoginRequest) => {
    const { access_token, user: loggedUser } = await authService.login(payload)
    tokenStorage.set(access_token)
    setUser(loggedUser)
    setRestoreError(null)
    setStatus('authenticated')
    return loggedUser
  }, [])

  /** Apenas cria a conta; o login é feito em seguida por quem chamou. */
  const register = useCallback((payload: RegisterRequest) => authService.register(payload), [])

  const logout = useCallback(() => {
    tokenStorage.clear()
    setUser(null)
    setRestoreError(null)
    setStatus('anonymous')
  }, [])

  const retryRestore = useCallback(() => {
    setStatus('restoring')
    setRestoreAttempt((attempt) => attempt + 1)
  }, [])

  const value = useMemo<AuthContextValue>(
    () => ({ status, user, restoreError, login, register, logout, retryRestore }),
    [status, user, restoreError, login, register, logout, retryRestore],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
