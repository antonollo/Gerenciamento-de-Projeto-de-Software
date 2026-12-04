import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { createMemoryRouter, RouterProvider } from 'react-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { AuthProvider } from '@/hooks/auth/auth-provider'
import { routes } from '@/routes'
import { NETWORK_ERROR_MESSAGE } from '@/services/client/errors'
import { tokenStorage } from '@/services/client/token-storage'
import { authService } from '@/services/endpoints/auth'
import { sessionService } from '@/services/endpoints/sessions'

function renderAt(path: string) {
  const router = createMemoryRouter(routes, { initialEntries: [path] })
  render(
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>,
  )
  return router
}

const student = {
  id: 2,
  email: 'maria@alunos.utfpr.edu.br',
  role: 'student' as const,
  created_at: '2026-12-04T12:00:00Z',
}

describe('rotas e autenticação', () => {
  afterEach(() => vi.restoreAllMocks())

  it('redireciona para o login quando não há token', async () => {
    renderAt('/professor')
    expect(await screen.findByRole('heading', { name: 'Entrar no Dúvidas em Aula' })).toBeInTheDocument()
  })

  it('restaura a sessão salva ao recarregar (US03)', async () => {
    tokenStorage.set('token-valido')
    const me = vi.spyOn(authService, 'me').mockResolvedValue(student)

    renderAt('/aluno')

    expect(await screen.findByRole('heading', { name: 'Entrar em uma aula' })).toBeInTheDocument()
    expect(me).toHaveBeenCalledOnce()
  })

  it('estudante não acessa rotas do professor', async () => {
    tokenStorage.set('token-valido')
    vi.spyOn(authService, 'me').mockResolvedValue(student)
    vi.spyOn(sessionService, 'listMine')

    const router = renderAt('/professor')

    expect(await screen.findByRole('heading', { name: 'Entrar em uma aula' })).toBeInTheDocument()
    expect(router.state.location.pathname).toBe('/aluno')
  })

  it('login com falha de rede preserva os dados digitados', async () => {
    vi.spyOn(authService, 'login').mockRejectedValue({ kind: 'network', message: NETWORK_ERROR_MESSAGE })
    const user = userEvent.setup()
    renderAt('/entrar')

    await user.type(await screen.findByLabelText('E-mail institucional'), 'maria@alunos.utfpr.edu.br')
    await user.type(screen.getByLabelText('Senha', { selector: 'input' }), 'senha12345')
    await user.click(screen.getByRole('button', { name: 'Entrar' }))

    expect(await screen.findByText('Falha de conexão')).toBeInTheDocument()
    expect(screen.getByLabelText('E-mail institucional')).toHaveValue('maria@alunos.utfpr.edu.br')
    expect(screen.getByLabelText('Senha', { selector: 'input' })).toHaveValue('senha12345')
    expect(screen.getByRole('button', { name: 'Tentar novamente' })).toBeInTheDocument()
  })
})
