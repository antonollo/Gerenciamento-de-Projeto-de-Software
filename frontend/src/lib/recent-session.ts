import { readItem, removeItem, writeItem } from './storage'

const KEY = 'engajamento.recent_session'

export interface RecentSession {
  joinCode: string
  title: string
}

export const recentSession = {
  get(): RecentSession | null {
    const raw = readItem(KEY)
    if (!raw) return null
    try {
      const parsed = JSON.parse(raw) as RecentSession
      return parsed.joinCode && parsed.title ? parsed : null
    } catch {
      return null
    }
  },
  set(session: RecentSession) {
    writeItem(KEY, JSON.stringify(session))
  },
  clear() {
    removeItem(KEY)
  },
}

const draftKey = (sessionId: number) => `engajamento.draft.${sessionId}`

/** Rascunho da dúvida, preservado se a página for recarregada antes do envio. */
export const questionDraft = {
  get: (sessionId: number) => readItem(draftKey(sessionId), 'session') ?? '',
  set: (sessionId: number, value: string) =>
    value ? writeItem(draftKey(sessionId), value, 'session') : removeItem(draftKey(sessionId), 'session'),
  clear: (sessionId: number) => removeItem(draftKey(sessionId), 'session'),
}
