export type QuestionStatus = 'aberta' | 'visualizada' | 'resolvida'
export type QuestionSort = 'votes' | 'recent'
export type QuestionStatusFilter = QuestionStatus | 'all'

/** Dúvida pública: nunca carrega identidade do autor ou dos votantes. */
export interface Question {
  id: number
  session_id: number
  content: string
  status: QuestionStatus
  votes_count: number
  has_voted: boolean
  created_at: string
}

export interface CreateQuestionRequest {
  content: string
}

export interface UpdateQuestionStatusRequest {
  status: QuestionStatus
}

export interface VoteToggleResponse {
  question_id: number
  votes_count: number
  has_voted: boolean
}

export interface ListQuestionsParams {
  sort?: QuestionSort
  status?: QuestionStatusFilter
}

export const QUESTION_CONTENT_MIN = 5
export const QUESTION_CONTENT_MAX = 500
