import { useCallback, useEffect, useState, type FormEvent } from 'react'
import { CircleCheck, CircleDot, Loader2, Presentation } from 'lucide-react'
import { Link, useNavigate } from 'react-router'
import { toast } from 'sonner'
import { EmptyState } from '@/components/common/empty-state'
import { FilterTabs, ListBox } from '@/components/common/list-box'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Skeleton } from '@/components/ui/skeleton'
import { formatDateTime, formatRelativeTime } from '@/lib/formatters'
import { normalizeApiError } from '@/services/client/errors'
import { sessionService } from '@/services/endpoints/sessions'
import { usePageChrome } from '@/layouts/page-chrome'
import { paths } from '@/routes/paths'
import type { ApiError } from '@/types/api'
import type { ClassSession } from '@/types/session'

const TITLE_MIN = 3
const TITLE_MAX = 150

type SessionFilter = 'active' | 'closed'

function CreateSessionForm({ onCreated }: { onCreated: (session: ClassSession) => void }) {
  const [title, setTitle] = useState('')
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)
  const length = title.trim().length
  const valid = length >= TITLE_MIN && length <= TITLE_MAX
  const [attempted, setAttempted] = useState(false)
  const tooShort = (attempted || length > 0) && length < TITLE_MIN

  const submit = async () => {
    setAttempted(true)
    if (pending || !valid) return
    setPending(true)
    setError(null)
    try {
      const created = await sessionService.create({ title: title.trim() })
      setTitle('')
      setAttempted(false)
      onCreated(created)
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
    <form onSubmit={handleSubmit} className="overflow-hidden rounded-md border">
      <div className="grid gap-2 p-4">
        <label htmlFor="session-title" className="text-sm font-semibold">
          Nova sessão
        </label>
        <div className="flex flex-col gap-2 sm:flex-row">
          <Input
            id="session-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Título da aula, ex.: Aula 12 — Gerenciamento de riscos"
            maxLength={TITLE_MAX}
            disabled={pending}
            aria-invalid={error?.fieldErrors?.title || tooShort ? true : undefined}
            aria-describedby="session-title-hint"
          />
          <Button type="submit" disabled={pending} className="sm:w-auto">
            {pending && <Loader2 className="animate-spin" aria-hidden="true" />}
            {pending ? 'Criando…' : 'Criar sessão'}
          </Button>
        </div>
        <p
          id="session-title-hint"
          className={tooShort ? 'text-xs font-medium text-destructive' : 'text-xs text-muted-foreground'}
        >
          {error?.fieldErrors?.title ??
            (tooShort
              ? `Use pelo menos ${TITLE_MIN} caracteres.`
              : 'Um código de 6 caracteres é gerado para os estudantes entrarem.')}
        </p>
        <RequestErrorAlert error={error} onRetry={submit} retrying={pending} />
      </div>
    </form>
  )
}

function SessionRow({ session }: { session: ClassSession }) {
  const Icon = session.is_active ? CircleDot : CircleCheck

  return (
    <li className="flex items-start gap-3 px-3 py-3 hover:bg-muted/60 sm:px-4">
      <Icon
        className={session.is_active ? 'mt-0.5 size-4 shrink-0 text-primary' : 'mt-0.5 size-4 shrink-0 text-muted-foreground'}
        aria-label={session.is_active ? 'Ao vivo' : 'Encerrada'}
      />
      <div className="grid min-w-0 flex-1 gap-1">
        <Link
          to={paths.professorSession(session.id)}
          className="truncate font-semibold hover:text-link hover:underline"
        >
          {session.title}
        </Link>
        <p className="flex flex-wrap gap-x-3 text-xs text-muted-foreground">
          <span>
            Código <span className="font-mono font-semibold text-foreground">{session.join_code}</span>
          </span>
          <span title={formatDateTime(session.created_at)}>Criada {formatRelativeTime(session.created_at)}</span>
          {session.closed_at && <span>Encerrada {formatRelativeTime(session.closed_at)}</span>}
        </p>
      </div>
    </li>
  )
}

export function ProfessorHomePage() {
  const navigate = useNavigate()
  const [sessions, setSessions] = useState<ClassSession[] | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<ApiError | null>(null)
  const [filter, setFilter] = useState<SessionFilter>('active')
  usePageChrome([{ label: 'Minhas sessões' }])

  const load = useCallback(async () => {
    setLoading(true)
    setError(null)
    try {
      setSessions(await sessionService.listMine())
    } catch (err) {
      setError(normalizeApiError(err))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    void load()
  }, [load])

  const handleCreated = (session: ClassSession) => {
    toast.success(`Sessão criada. Código: ${session.join_code}`)
    navigate(paths.professorSession(session.id))
  }

  const active = sessions?.filter((session) => session.is_active) ?? []
  const closed = sessions?.filter((session) => !session.is_active) ?? []
  const visible = filter === 'active' ? active : closed

  return (
    <div className="mx-auto grid w-full max-w-4xl gap-6">
      <CreateSessionForm onCreated={handleCreated} />

      {loading && !sessions ? (
        <ListBox header={<Skeleton className="h-5 w-48" />}>
          <div className="grid gap-3 p-4">
            <Skeleton className="h-10 w-full" />
            <Skeleton className="h-10 w-full" />
          </div>
        </ListBox>
      ) : error && !sessions ? (
        <RequestErrorAlert error={error} onRetry={load} retrying={loading} />
      ) : (
        <ListBox
          header={
            <FilterTabs
              value={filter}
              onChange={setFilter}
              ariaLabel="Filtrar sessões"
              options={[
                {
                  value: 'active',
                  label: 'em andamento',
                  count: active.length,
                  icon: <CircleDot aria-hidden="true" />,
                },
                {
                  value: 'closed',
                  label: closed.length === 1 ? 'encerrada' : 'encerradas',
                  count: closed.length,
                  icon: <CircleCheck aria-hidden="true" />,
                },
              ]}
            />
          }
        >
          {visible.length === 0 ? (
            <EmptyState
              bare
              icon={Presentation}
              title={filter === 'active' ? 'Nenhuma sessão em andamento' : 'Nenhuma sessão encerrada'}
              description={
                filter === 'active'
                  ? 'Crie uma sessão acima no começo da aula e mostre o código para a turma.'
                  : 'As sessões que você encerrar ficam aqui, com as dúvidas da turma.'
              }
            />
          ) : (
            <ul className="divide-y">
              {visible.map((session) => (
                <SessionRow key={session.id} session={session} />
              ))}
            </ul>
          )}
        </ListBox>
      )}
    </div>
  )
}
