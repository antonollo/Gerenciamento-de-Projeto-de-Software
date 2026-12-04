export type ApiErrorKind = 'network' | 'timeout' | 'http'

/** Erro normalizado de qualquer chamada à API. */
export interface ApiError {
  kind: ApiErrorKind
  /** Código HTTP, quando houver resposta do servidor. */
  status?: number
  /** Mensagem pronta para exibir ao usuário. */
  message: string
  /** Mensagens de validação por campo (respostas 422 do Pydantic). */
  fieldErrors?: Record<string, string>
}

export interface HealthResponse {
  status: string
  service: string
}

/** Item de erro de validação devolvido pelo FastAPI/Pydantic. */
export interface ValidationErrorItem {
  loc: Array<string | number>
  msg: string
  type: string
  ctx?: Record<string, unknown>
}
