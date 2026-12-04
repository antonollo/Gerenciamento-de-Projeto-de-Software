import { normalizeJoinCode } from '@/lib/formatters'
import { api } from '@/services/client/api'
import type { ClassSession, CreateSessionRequest, SessionJoin } from '@/types/session'

export const sessionService = {
  async create(payload: CreateSessionRequest): Promise<ClassSession> {
    const { data } = await api.post<ClassSession>('/sessions', payload)
    return data
  },

  async listMine(): Promise<ClassSession[]> {
    const { data } = await api.get<ClassSession[]>('/sessions')
    return data
  },

  async join(joinCode: string): Promise<SessionJoin> {
    const code = encodeURIComponent(normalizeJoinCode(joinCode))
    const { data } = await api.get<SessionJoin>(`/sessions/join/${code}`)
    return data
  },

  async close(sessionId: number): Promise<ClassSession> {
    const { data } = await api.patch<ClassSession>(`/sessions/${sessionId}/close`)
    return data
  },
}
