import { useState, type FormEvent } from 'react'
import { Loader2 } from 'lucide-react'
import { Link, useNavigate } from 'react-router'
import { FormField } from '@/components/common/form-field'
import { PasswordInput } from '@/components/common/password-input'
import { AuthAside, AuthPanel, AuthTitle } from '@/components/common/auth-card'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { useAuth } from '@/hooks/auth/use-auth'
import { normalizeApiError } from '@/services/client/errors'
import { paths } from '@/routes/paths'
import type { ApiError } from '@/types/api'

const STUDENT_DOMAIN = '@alunos.utfpr.edu.br'
const PASSWORD_MIN = 8

interface LocalErrors {
  email?: string
  password?: string
  confirm?: string
}

function validate(email: string, password: string, confirm: string): LocalErrors {
  const errors: LocalErrors = {}
  const normalized = email.trim().toLowerCase()
  if (!normalized) errors.email = 'Informe seu e-mail institucional.'
  else if (!normalized.endsWith(STUDENT_DOMAIN)) errors.email = `Use um e-mail ${STUDENT_DOMAIN}.`
  if (password.length < PASSWORD_MIN) errors.password = `Use pelo menos ${PASSWORD_MIN} caracteres.`
  if (confirm !== password) errors.confirm = 'As senhas não coincidem.'
  return errors
}

export function RegisterPage() {
  const { register, login } = useAuth()
  const navigate = useNavigate()
  const [registeredEmail, setRegisteredEmail] = useState<string | null>(null)

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [showErrors, setShowErrors] = useState(false)
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)

  const localErrors = validate(email, password, confirm)
  const visibleErrors: LocalErrors = showErrors ? localErrors : {}

  const submit = async () => {
    if (pending) return
    setShowErrors(true)
    if (Object.keys(localErrors).length > 0) return

    setPending(true)
    setError(null)
    const credentials = { email: email.trim().toLowerCase(), password }
    try {
      // Se a conta já foi criada e só o login falhou (ex.: queda de rede), não cadastra de novo.
      if (registeredEmail !== credentials.email) {
        await register(credentials)
        setRegisteredEmail(credentials.email)
      }
      await login(credentials)
      navigate(paths.studentHome, { replace: true })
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
      <AuthTitle>Criar conta de estudante</AuthTitle>

      <RequestErrorAlert error={error} onRetry={submit} retrying={pending} className="mb-4" />

      <AuthPanel>
        <form onSubmit={handleSubmit} className="grid gap-4" noValidate>
          <FormField
            label="E-mail institucional"
            error={visibleErrors.email ?? error?.fieldErrors?.email}
            hint={`Somente e-mails ${STUDENT_DOMAIN}`}
          >
            {(field) => (
              <Input
                {...field}
                type="email"
                inputMode="email"
                autoComplete="email"
                autoFocus
                placeholder={`seunome${STUDENT_DOMAIN}`}
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
              />
            )}
          </FormField>

          <FormField
            label="Senha"
            error={visibleErrors.password ?? error?.fieldErrors?.password}
            hint={`Pelo menos ${PASSWORD_MIN} caracteres.`}
          >
            {(field) => (
              <PasswordInput
                {...field}
                autoComplete="new-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
            )}
          </FormField>

          <FormField label="Confirmar senha" error={visibleErrors.confirm}>
            {(field) => (
              <PasswordInput
                {...field}
                autoComplete="new-password"
                value={confirm}
                onChange={(event) => setConfirm(event.target.value)}
                required
              />
            )}
          </FormField>

          <Button type="submit" className="mt-1 w-full" disabled={pending}>
            {pending && <Loader2 className="animate-spin" aria-hidden="true" />}
            {pending ? 'Criando conta…' : 'Criar conta'}
          </Button>
        </form>
      </AuthPanel>

      <AuthAside>
        Já tem conta?{' '}
        <Link to={paths.login} className="text-link hover:underline">
          Entrar
        </Link>
      </AuthAside>
    </>
  )
}
