import { useCallback, useEffect, useRef, useState } from 'react'
import { env } from '@/lib/env'
import { normalizeApiError } from '@/services/client/errors'
import { questionService } from '@/services/endpoints/questions'
import type { ApiError } from '@/types/api'
import type { Question, QuestionSort, QuestionStatusFilter } from '@/types/question'
import { useDocumentVisible } from './use-document-visible'

interface Options {
  sessionId: number | null
  sort?: QuestionSort
  status?: QuestionStatusFilter
  intervalMs?: number
  enabled?: boolean
}

export interface SessionQuestionsState {
  questions: Question[]
  /** Primeiro carregamento, ainda sem nenhuma lista. */
  isLoading: boolean
  /** Atualização em andamento (automática ou manual). */
  isRefreshing: boolean
  /** Erro da última tentativa; a lista anterior é preservada. */
  error: ApiError | null
  lastUpdatedAt: Date | null
  refresh: () => Promise<void>
  /** Atualização local imediata (ex.: após votar ou mudar o estado). */
  updateQuestion: (questionId: number, patch: Partial<Question>) => void
  addQuestion: (question: Question) => void
}

/**
 * Lista de dúvidas da sessão com polling leve (US02, US07): atualiza a cada
 * `intervalMs`, pausa quando a aba fica oculta e preserva a última lista
 * carregada se uma atualização falhar.
 */
export function useSessionQuestions({
  sessionId,
  sort = 'votes',
  status = 'all',
  intervalMs = env.pollingIntervalMs,
  enabled = true,
}: Options): SessionQuestionsState {
  const [questions, setQuestions] = useState<Question[]>([])
  const [hasLoaded, setHasLoaded] = useState(false)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const [lastUpdatedAt, setLastUpdatedAt] = useState<Date | null>(null)
  const visible = useDocumentVisible()

  const requestIdRef = useRef(0)
  const abortRef = useRef<AbortController | null>(null)

  const active = enabled && sessionId !== null

  const fetchQuestions = useCallback(async () => {
    if (sessionId === null) return

    abortRef.current?.abort()
    const controller = new AbortController()
    abortRef.current = controller
    const requestId = ++requestIdRef.current

    setIsRefreshing(true)
    try {
      const data = await questionService.list(sessionId, { sort, status }, controller.signal)
      if (requestId !== requestIdRef.current) return
      setQuestions(data)
      setError(null)
      setHasLoaded(true)
      setLastUpdatedAt(new Date())
    } catch (err) {
      if (controller.signal.aborted || requestId !== requestIdRef.current) return
      setError(normalizeApiError(err))
    } finally {
      if (requestId === requestIdRef.current) setIsRefreshing(false)
    }
  }, [sessionId, sort, status])

  // Ao trocar de sessão, ordenação ou filtro: busca de imediato.
  useEffect(() => {
    if (!active) return
    void fetchQuestions()
    return () => abortRef.current?.abort()
  }, [active, fetchQuestions])

  // Polling enquanto a aba estiver visível; ao voltar para a aba, atualiza na hora.
  const wasVisibleRef = useRef(visible)
  useEffect(() => {
    if (!active) return
    if (visible && !wasVisibleRef.current) void fetchQuestions()
    wasVisibleRef.current = visible
    if (!visible) return

    const timer = window.setInterval(() => void fetchQuestions(), intervalMs)
    return () => window.clearInterval(timer)
  }, [active, visible, intervalMs, fetchQuestions])

  const updateQuestion = useCallback((questionId: number, patch: Partial<Question>) => {
    setQuestions((current) => current.map((q) => (q.id === questionId ? { ...q, ...patch } : q)))
  }, [])

  const addQuestion = useCallback((question: Question) => {
    setQuestions((current) => (current.some((q) => q.id === question.id) ? current : [question, ...current]))
  }, [])

  return {
    questions,
    isLoading: active && !hasLoaded && !error,
    isRefreshing,
    error,
    lastUpdatedAt,
    refresh: fetchQuestions,
    updateQuestion,
    addQuestion,
  }
}
