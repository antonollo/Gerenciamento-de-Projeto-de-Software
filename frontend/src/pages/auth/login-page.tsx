import { useState, type FormEvent } from 'react'
import { Loader2 } from 'lucide-react'
import { Link, useLocation, useNavigate } from 'react-router'
import { FormField } from '@/components/common/form-field'
import { PasswordInput } from '@/components/common/password-input'
import { AuthAside, AuthPanel, AuthTitle } from '@/components/common/auth-card'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { useAuth } from '@/hooks/auth/use-auth'
import { normalizeApiError } from '@/services/client/errors'
import type { LocationState } from '@/routes/guards'
import { homePathFor, paths } from '@/routes/paths'
import type { ApiError } from '@/types/api'
import type { UserRole } from '@/types/auth'

function canOpen(path: string | undefined, role: UserRole): path is string {
  if (!path) return false
  return role === 'professor' ? path.startsWith(paths.professorHome) : path.startsWith(paths.studentHome)
}

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const from = (location.state as LocationState | null)?.from

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)

  const submit = async () => {
    if (pending) return
    if (!email.trim() || !password) {
      setError({
        kind: 'http',
        status: 422,
        message: 'Preencha e-mail e senha.',
        fieldErrors: {
          ...(email.trim() ? {} : { email: 'Informe seu e-mail institucional.' }),
          ...(password ? {} : { password: 'Informe sua senha.' }),
        },
      })
      return
    }
    setPending(true)
    setError(null)
    try {
      const user = await login({ email: email.trim(), password })
      navigate(canOpen(from, user.role) ? from : homePathFor(user.role), { replace: true })
    } catch (err) {
      setError(normalizeApiError(err))
    } finally {
      setPending(false)
    }
  }

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    void submit()
  }

  return (
    <>
      <AuthTitle>Entrar no Dúvidas em Aula</AuthTitle>

      <RequestErrorAlert
        error={error?.fieldErrors ? null : error}
        onRetry={submit}
        retrying={pending}
        className="mb-4"
      />

      <AuthPanel>
        <form onSubmit={handleSubmit} className="grid gap-4" noValidate>
          <FormField label="E-mail institucional" error={error?.fieldErrors?.email}>
            {(field) => (
              <Input
                {...field}
                type="email"
                inputMode="email"
                autoComplete="email"
                autoFocus
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
              />
            )}
          </FormField>

          <FormField label="Senha" error={error?.fieldErrors?.password}>
            {(field) => (
              <PasswordInput
                {...field}
                autoComplete="current-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
            )}
          </FormField>

          <Button type="submit" className="mt-1 w-full" disabled={pending}>
            {pending && <Loader2 className="animate-spin" aria-hidden="true" />}
            {pending ? 'Entrando…' : 'Entrar'}
          </Button>
        </form>
      </AuthPanel>

      <AuthAside>
        <p>
          Estudante e ainda não tem conta?{' '}
          <Link to={paths.register} className="text-link hover:underline">
            Criar conta
          </Link>
        </p>
        <p className="mt-2 text-xs text-muted-foreground">
          Professores entram com a conta institucional já cadastrada.
        </p>
      </AuthAside>
    </>
  )
}
