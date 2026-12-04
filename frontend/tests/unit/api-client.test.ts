import { AxiosError, AxiosHeaders, type AxiosAdapter, type InternalAxiosRequestConfig } from 'axios'
import { describe, expect, it, vi } from 'vitest'
import { createApiClient, UNAUTHORIZED_EVENT } from '@/services/client/api'
import { NETWORK_ERROR_MESSAGE, TIMEOUT_ERROR_MESSAGE } from '@/services/client/errors'
import { tokenStorage } from '@/services/client/token-storage'

function respond(status: number, data: unknown): AxiosAdapter {
  return async (config: InternalAxiosRequestConfig) => {
    const response = { data, status, statusText: '', headers: {}, config }
    if (status >= 400) {
      throw new AxiosError('error', String(status), config, null, response)
    }
    return response
  }
}

function clientWith(adapter: AxiosAdapter) {
  const client = createApiClient('http://api.test/api/v1', 1000)
  client.defaults.adapter = adapter
  return client
}

describe('cliente HTTP', () => {
  it('anexa o token Bearer salvo', async () => {
    tokenStorage.set('abc.def')
    let authorization: unknown
    const client = clientWith(async (config) => {
      authorization = AxiosHeaders.from(config.headers).get('Authorization')
      return { data: {}, status: 200, statusText: 'OK', headers: {}, config }
    })

    await client.get('/auth/me')

    expect(authorization).toBe('Bearer abc.def')
  })

  it('normaliza falha de rede', async () => {
    const client = clientWith(async (config) => {
      throw new AxiosError('Network Error', 'ERR_NETWORK', config)
    })

    await expect(client.get('/health')).rejects.toEqual({ kind: 'network', message: NETWORK_ERROR_MESSAGE })
  })

  it('normaliza tempo limite excedido', async () => {
    const client = clientWith(async (config) => {
      throw new AxiosError('timeout', 'ECONNABORTED', config)
    })

    await expect(client.get('/health')).rejects.toMatchObject({ kind: 'timeout', message: TIMEOUT_ERROR_MESSAGE })
  })

  it('usa a mensagem do backend em erros de domínio', async () => {
    const client = clientWith(respond(410, { detail: 'Sessão encerrada.' }))

    await expect(client.get('/sessions/join/ABC123')).rejects.toMatchObject({
      kind: 'http',
      status: 410,
      message: 'Sessão encerrada.',
    })
  })

  it('traduz erros de validação 422 por campo', async () => {
    const client = clientWith(
      respond(422, {
        detail: [{ loc: ['body', 'password'], msg: 'too short', type: 'string_too_short', ctx: { min_length: 8 } }],
      }),
    )

    await expect(client.post('/auth/register', {})).rejects.toMatchObject({
      status: 422,
      fieldErrors: { password: 'Use pelo menos 8 caracteres.' },
    })
  })

  it('em 401 fora do login, apaga o token e avisa a aplicação', async () => {
    tokenStorage.set('expirado')
    const listener = vi.fn()
    window.addEventListener(UNAUTHORIZED_EVENT, listener)
    const client = clientWith(respond(401, { detail: 'Token de acesso inválido ou expirado.' }))

    await expect(client.get('/auth/me')).rejects.toMatchObject({ status: 401 })

    expect(tokenStorage.get()).toBeNull()
    expect(listener).toHaveBeenCalledOnce()
    window.removeEventListener(UNAUTHORIZED_EVENT, listener)
  })

  it('não trata 401 do login como sessão expirada', async () => {
    const listener = vi.fn()
    window.addEventListener(UNAUTHORIZED_EVENT, listener)
    const client = clientWith(respond(401, { detail: 'Credenciais inválidas.' }))

    await expect(client.post('/auth/login', {})).rejects.toMatchObject({ message: 'Credenciais inválidas.' })

    expect(listener).not.toHaveBeenCalled()
    window.removeEventListener(UNAUTHORIZED_EVENT, listener)
  })
})
