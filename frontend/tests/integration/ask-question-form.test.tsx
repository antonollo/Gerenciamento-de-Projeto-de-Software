import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { AskQuestionForm } from '@/components/common/ask-question-form'
import { NETWORK_ERROR_MESSAGE } from '@/services/client/errors'
import { questionService } from '@/services/endpoints/questions'
import type { Question } from '@/types/question'

const TEXT = 'Como funciona o caminho crítico?'

const created: Question = {
  id: 7,
  session_id: 1,
  content: TEXT,
  status: 'aberta',
  votes_count: 0,
  has_voted: false,
  created_at: '2026-12-04T12:00:00Z',
}

function setup() {
  const onCreated = vi.fn()
  const onSessionClosed = vi.fn()
  render(<AskQuestionForm sessionId={1} onCreated={onCreated} onSessionClosed={onSessionClosed} />)
  return { onCreated, onSessionClosed, user: userEvent.setup() }
}

describe('AskQuestionForm', () => {
  afterEach(() => vi.restoreAllMocks())

  it('avisa que o envio é anônimo antes de enviar', () => {
    setup()
    expect(screen.getByText(/Enviada sem seu nome/)).toBeInTheDocument()
    expect(screen.getByText(/Ninguém vê quem perguntou/)).toBeInTheDocument()
  })

  it('bloqueia textos com menos de 5 caracteres', async () => {
    const create = vi.spyOn(questionService, 'create')
    const { user } = setup()
    await user.type(screen.getByLabelText('Sua dúvida'), 'oi')
    await user.click(screen.getByRole('button', { name: 'Enviar dúvida' }))
    expect(create).not.toHaveBeenCalled()
    expect(screen.getByText('Mínimo de 5 caracteres')).toBeInTheDocument()
  })

  it('mostra "Enviando…" e limpa o texto só após a confirmação', async () => {
    let resolve!: (value: Question) => void
    vi.spyOn(questionService, 'create').mockReturnValue(new Promise((r) => (resolve = r)))
    const { user, onCreated } = setup()

    await user.type(screen.getByLabelText('Sua dúvida'), TEXT)
    await user.click(screen.getByRole('button', { name: 'Enviar dúvida' }))

    expect(screen.getByRole('button', { name: 'Enviando…' })).toBeDisabled()
    expect(screen.getByLabelText('Sua dúvida')).toHaveValue(TEXT)

    resolve(created)
    await waitFor(() => expect(onCreated).toHaveBeenCalledWith(created))
    expect(screen.getByLabelText('Sua dúvida')).toHaveValue('')
  })

  it('preserva o texto e oferece nova tentativa em falha de rede', async () => {
    const create = vi
      .spyOn(questionService, 'create')
      .mockRejectedValueOnce({ kind: 'network', message: NETWORK_ERROR_MESSAGE })
      .mockResolvedValueOnce(created)
    const { user, onCreated } = setup()

    await user.type(screen.getByLabelText('Sua dúvida'), TEXT)
    await user.click(screen.getByRole('button', { name: 'Enviar dúvida' }))

    expect(await screen.findByText('Falha de conexão')).toBeInTheDocument()
    expect(screen.getByLabelText('Sua dúvida')).toHaveValue(TEXT)

    await user.click(screen.getByRole('button', { name: 'Tentar novamente' }))
    await waitFor(() => expect(onCreated).toHaveBeenCalled())
    expect(create).toHaveBeenCalledTimes(2)
  })

  it('avisa quando a sessão foi encerrada (409)', async () => {
    vi.spyOn(questionService, 'create').mockRejectedValue({
      kind: 'http',
      status: 409,
      message: 'A sessão está encerrada.',
    })
    const { user, onSessionClosed } = setup()

    await user.type(screen.getByLabelText('Sua dúvida'), TEXT)
    await user.click(screen.getByRole('button', { name: 'Enviar dúvida' }))

    await waitFor(() => expect(onSessionClosed).toHaveBeenCalled())
  })
})
