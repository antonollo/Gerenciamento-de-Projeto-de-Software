import { act, renderHook, waitFor } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { useSessionQuestions } from '@/hooks/use-session-questions'
import { NETWORK_ERROR_MESSAGE } from '@/services/client/errors'
import { questionService } from '@/services/endpoints/questions'
import type { Question } from '@/types/question'

const question = (id: number, votes = 0): Question => ({
  id,
  session_id: 1,
  content: `Dúvida ${id}`,
  status: 'aberta',
  votes_count: votes,
  has_voted: false,
  created_at: '2026-12-04T12:00:00Z',
})

describe('useSessionQuestions', () => {
  beforeEach(() => {
    vi.useFakeTimers({ shouldAdvanceTime: true })
  })

  afterEach(() => {
    vi.useRealTimers()
    vi.restoreAllMocks()
  })

  it('carrega a lista e atualiza a cada intervalo', async () => {
    const list = vi
      .spyOn(questionService, 'list')
      .mockResolvedValueOnce([question(1)])
      .mockResolvedValue([question(1), question(2)])

    const { result } = renderHook(() => useSessionQuestions({ sessionId: 1, intervalMs: 8000 }))

    await waitFor(() => expect(result.current.questions).toHaveLength(1))
    expect(list).toHaveBeenCalledWith(1, { sort: 'votes', status: 'all' }, expect.any(AbortSignal))

    await act(async () => {
      await vi.advanceTimersByTimeAsync(8000)
    })

    await waitFor(() => expect(result.current.questions).toHaveLength(2))
  })

  it('preserva a última lista quando uma atualização falha', async () => {
    vi.spyOn(questionService, 'list')
      .mockResolvedValueOnce([question(1, 3)])
      .mockRejectedValue({ kind: 'network', message: NETWORK_ERROR_MESSAGE })

    const { result } = renderHook(() => useSessionQuestions({ sessionId: 1, intervalMs: 8000 }))
    await waitFor(() => expect(result.current.questions).toHaveLength(1))

    await act(async () => {
      await result.current.refresh()
    })

    expect(result.current.error).toMatchObject({ kind: 'network' })
    expect(result.current.questions).toEqual([question(1, 3)])
  })

  it('pausa o polling com a aba oculta', async () => {
    const list = vi.spyOn(questionService, 'list').mockResolvedValue([question(1)])
    const visibility = vi.spyOn(document, 'visibilityState', 'get').mockReturnValue('visible')

    renderHook(() => useSessionQuestions({ sessionId: 1, intervalMs: 8000 }))
    await waitFor(() => expect(list).toHaveBeenCalledTimes(1))

    visibility.mockReturnValue('hidden')
    act(() => {
      document.dispatchEvent(new Event('visibilitychange'))
    })

    await act(async () => {
      await vi.advanceTimersByTimeAsync(24_000)
    })

    expect(list).toHaveBeenCalledTimes(1)
  })

  it('não busca nada sem sessão', () => {
    const list = vi.spyOn(questionService, 'list')
    const { result } = renderHook(() => useSessionQuestions({ sessionId: null }))

    expect(list).not.toHaveBeenCalled()
    expect(result.current.isLoading).toBe(false)
  })
})
