import { isAxiosError } from 'axios'
import type { ApiError, ValidationErrorItem } from '@/types/api'

export const NETWORK_ERROR_MESSAGE = 'Não foi possível conectar ao servidor. Verifique sua conexão e tente novamente.'
export const TIMEOUT_ERROR_MESSAGE = 'O servidor demorou para responder. Verifique sua conexão e tente novamente.'

const FALLBACK_BY_STATUS: Record<number, string> = {
  400: 'Requisição inválida.',
  401: 'Sua sessão expirou. Entre novamente.',
  403: 'Você não tem permissão para esta ação.',
  404: 'Recurso não encontrado.',
  409: 'Esta ação não pode ser concluída agora.',
  410: 'Este recurso não está mais disponível.',
  422: 'Confira os dados informados.',
  503: 'Serviço temporariamente indisponível. Tente novamente em instantes.',
}

function describeValidationItem(item: ValidationErrorItem): string {
  const ctx = item.ctx ?? {}
  switch (item.type) {
    case 'missing':
      return 'Campo obrigatório.'
    case 'string_too_short':
      return ctx.min_length ? `Use pelo menos ${String(ctx.min_length)} caracteres.` : 'Texto muito curto.'
    case 'string_too_long':
      return ctx.max_length ? `Use no máximo ${String(ctx.max_length)} caracteres.` : 'Texto muito longo.'
    case 'value_error':
      return item.msg.toLowerCase().includes('email') ? 'Informe um e-mail válido.' : item.msg
    case 'enum':
      return 'Valor não permitido.'
    case 'extra_forbidden':
      return 'Campo não permitido.'
    default:
      return item.msg
  }
}

function isValidationList(detail: unknown): detail is ValidationErrorItem[] {
  return Array.isArray(detail) && detail.every((item) => typeof item === 'object' && item && 'loc' in item)
}

/** Converte qualquer erro (Axios ou não) em um `ApiError` pronto para a interface. */
export function normalizeApiError(error: unknown): ApiError {
  if (isApiError(error)) return error

  if (isAxiosError(error)) {
    if (error.code === 'ECONNABORTED' || error.code === 'ETIMEDOUT') {
      return { kind: 'timeout', message: TIMEOUT_ERROR_MESSAGE }
    }

    if (!error.response) {
      return { kind: 'network', message: NETWORK_ERROR_MESSAGE }
    }

    const { status, data } = error.response
    const detail = (data as { detail?: unknown } | undefined)?.detail

    if (typeof detail === 'string' && detail.trim()) {
      return { kind: 'http', status, message: detail }
    }

    if (isValidationList(detail)) {
      const fieldErrors: Record<string, string> = {}
      for (const item of detail) {
        const field = String(item.loc[item.loc.length - 1] ?? 'form')
        fieldErrors[field] ??= describeValidationItem(item)
      }
      return {
        kind: 'http',
        status,
        message: FALLBACK_BY_STATUS[422],
        fieldErrors,
      }
    }

    return {
      kind: 'http',
      status,
      message: FALLBACK_BY_STATUS[status] ?? 'Ocorreu um erro inesperado. Tente novamente.',
    }
  }

  return { kind: 'network', message: NETWORK_ERROR_MESSAGE }
}

export function isApiError(value: unknown): value is ApiError {
  return (
    typeof value === 'object' &&
    value !== null &&
    'kind' in value &&
    'message' in value &&
    ['network', 'timeout', 'http'].includes((value as ApiError).kind)
  )
}

/** Indica falhas de conexão (sem resposta do servidor), em que vale tentar de novo. */
export function isConnectionError(error: ApiError | null | undefined): boolean {
  return error?.kind === 'network' || error?.kind === 'timeout'
}
