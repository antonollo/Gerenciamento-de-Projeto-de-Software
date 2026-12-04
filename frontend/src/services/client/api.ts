import axios, { type AxiosInstance } from 'axios'
import { env } from '@/lib/env'
import { normalizeApiError } from './errors'
import { tokenStorage } from './token-storage'

/** Evento disparado quando o servidor rejeita o token (401) fora do login. */
export const UNAUTHORIZED_EVENT = 'engajamento:unauthorized'

/** Rotas em que um 401 é resposta esperada e não significa sessão expirada. */
const AUTH_ENDPOINTS = ['/auth/login', '/auth/register']

export function createApiClient(baseURL = env.apiUrl, timeout = env.apiTimeoutMs): AxiosInstance {
  const instance = axios.create({
    baseURL,
    timeout,
    headers: { 'Content-Type': 'application/json' },
  })

  instance.interceptors.request.use((config) => {
    const token = tokenStorage.get()
    if (token) {
      config.headers.set('Authorization', `Bearer ${token}`)
    }
    return config
  })

  instance.interceptors.response.use(
    (response) => response,
    (error: unknown) => {
      const normalized = normalizeApiError(error)
      const url = axios.isAxiosError(error) ? (error.config?.url ?? '') : ''
      const isAuthEndpoint = AUTH_ENDPOINTS.some((path) => url.endsWith(path))

      if (normalized.status === 401 && !isAuthEndpoint) {
        tokenStorage.clear()
        window.dispatchEvent(new Event(UNAUTHORIZED_EVENT))
      }

      return Promise.reject(normalized)
    },
  )

  return instance
}

export const api = createApiClient()
