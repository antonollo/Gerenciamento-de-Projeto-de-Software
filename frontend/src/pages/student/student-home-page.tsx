import { useState, type FormEvent } from 'react'
import { History, Loader2 } from 'lucide-react'
import { Link, useNavigate } from 'react-router'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { Button } from '@/components/ui/button'
import { isCompleteJoinCode, normalizeJoinCode } from '@/lib/formatters'
import { recentSession } from '@/lib/recent-session'
import { normalizeApiError } from '@/services/client/errors'
import { sessionService } from '@/services/endpoints/sessions'
import { usePageChrome } from '@/layouts/page-chrome'
import { paths } from '@/routes/paths'
import type { ApiError } from '@/types/api'

const JOIN_ERRORS: Record<number, string> = {
  404: 'Nenhuma sessão encontrada com esse código. Confira com o professor.',
  410: 'Essa sessão já foi encerrada pelo professor.',
  422: 'O código tem 6 letras ou números.',
}

export function StudentHomePage() {
  const navigate = useNavigate()
  const [code, setCode] = useState('')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const recent = recentSession.get()
  usePageChrome([{ label: 'Entrar em uma aula' }])

  const submit = async () => {
    if (pending) return
    if (!isCompleteJoinCode(code)) {
      setError({ kind: 'http', status: 422, message: JOIN_ERRORS[422] })
      return
    }
    setPending(true)
    setError(null)
    try {
      const session = await sessionService.join(code)
      recentSession.set({ joinCode: session.join_code, title: session.title })
      navigate(paths.studentSession(session.join_code))
    } catch (err) {
      const apiError = normalizeApiError(err)
      const message = apiError.status ? JOIN_ERRORS[apiError.status] : undefined
      setError(message ? { ...apiError, message } : apiError)
    } finally {
      setPending(false)
    }
  }

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    void submit()
  }

  return (
    <div className="mx-auto grid w-full max-w-xl content-start gap-6 sm:pt-6">
      <form onSubmit={handleSubmit} className="grid gap-4 rounded-md border p-4 sm:p-5">
        <div className="grid gap-1">
          <label htmlFor="join-code" className="font-semibold">
            Código da aula
          </label>
          <p id="join-code-rules" className="text-sm text-muted-foreground">
            6 letras ou números. Peça ao professor: ele aparece no quadro ou no projetor.
          </p>
        </div>
        <div className="flex gap-2">
          <input
            id="join-code"
            value={code}
            onChange={(event) => {
              setCode(normalizeJoinCode(event.target.value))
              if (error) setError(null)
            }}
            placeholder="Ex.: ABC123"
            autoComplete="off"
            autoCapitalize="characters"
            autoFocus
            spellCheck={false}
            maxLength={6}
            aria-invalid={error ? true : undefined}
            aria-describedby="join-code-rules"
            className="h-11 w-full min-w-0 rounded-md border border-input bg-background px-3 font-mono text-xl font-semibold tracking-[0.2em] uppercase outline-none placeholder:font-sans placeholder:text-base placeholder:font-normal placeholder:tracking-normal placeholder:normal-case placeholder:text-muted-foreground focus-visible:border-ring focus-visible:outline-2 focus-visible:-outline-offset-1 focus-visible:outline-ring aria-invalid:border-destructive"
          />
          <Button type="submit" disabled={pending} className="h-11 shrink-0 px-5">
            {pending && <Loader2 className="animate-spin" aria-hidden="true" />}
            {pending ? 'Procurando…' : 'Entrar'}
          </Button>
        </div>
        <RequestErrorAlert error={error} onRetry={submit} retrying={pending} />
      </form>

      {recent && (
        <section className="grid gap-2" aria-labelledby="recent-heading">
          <h2 id="recent-heading" className="text-sm font-semibold">
            Última aula
          </h2>
          <Link
            to={paths.studentSession(recent.joinCode)}
            className="group flex items-center gap-3 rounded-md border px-4 py-3 transition-colors hover:bg-muted"
          >
            <History className="size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
            <span className="min-w-0 flex-1 truncate font-semibold text-link group-hover:underline">
              {recent.title}
            </span>
            <span className="font-mono text-sm text-muted-foreground">{recent.joinCode}</span>
          </Link>
        </section>
      )}
    </div>
  )
}
