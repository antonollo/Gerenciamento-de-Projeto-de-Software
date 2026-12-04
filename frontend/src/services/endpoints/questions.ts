import { api } from '@/services/client/api'
import type {
  CreateQuestionRequest,
  ListQuestionsParams,
  Question,
  QuestionStatus,
  VoteToggleResponse,
} from '@/types/question'

const base = (sessionId: number) => `/sessions/${sessionId}/questions`

export const questionService = {
  async list(sessionId: number, params: ListQuestionsParams = {}, signal?: AbortSignal): Promise<Question[]> {
    const { data } = await api.get<Question[]>(base(sessionId), {
      params: { sort: params.sort ?? 'votes', status: params.status ?? 'all' },
      signal,
    })
    return data
  },

  async create(sessionId: number, payload: CreateQuestionRequest): Promise<Question> {
    const { data } = await api.post<Question>(base(sessionId), { content: payload.content.trim() })
    return data
  },

  async toggleVote(sessionId: number, questionId: number): Promise<VoteToggleResponse> {
    const { data } = await api.post<VoteToggleResponse>(`${base(sessionId)}/${questionId}/vote`)
    return data
  },

  async updateStatus(sessionId: number, questionId: number, status: QuestionStatus): Promise<Question> {
    const { data } = await api.patch<Question>(`${base(sessionId)}/${questionId}/status`, { status })
    return data
  },
}
