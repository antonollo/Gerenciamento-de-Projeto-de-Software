import { useCallback, useEffect, useMemo, useState } from 'react'
import { Inbox, Maximize2, SearchX } from 'lucide-react'
import { Link, useParams, useSearchParams } from 'react-router'
import { toast } from 'sonner'
import { CloseSessionButton } from '@/components/common/close-session-button'
import { EmptyState } from '@/components/common/empty-state'
import { FullPageLoader } from '@/components/common/full-page-status'
import { JoinCodeTab } from '@/components/common/join-code-tab'
import { FilterTabs, ListBox } from '@/components/common/list-box'
import { ProjectorView } from '@/components/common/projector-view'
import { QuestionList, QuestionRow } from '@/components/common/question-row'
import { QuestionListSkeleton } from '@/components/common/question-list-skeleton'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { SessionStateBadge } from '@/components/common/session-state-badge'
import { StatusControl } from '@/components/common/status-control'
import { SortMenu } from '@/components/common/sort-menu'
import { OfflineNotice, RefreshButton } from '@/components/common/sync-status'
import { VoteButton } from '@/components/common/vote-button'
import { Button } from '@/components/ui/button'
import { useSessionQuestions } from '@/hooks/use-session-questions'
import { formatDateTime, formatRelativeTime } from '@/lib/formatters'
import { QUESTION_STATUS, QUESTION_STATUS_ORDER } from '@/lib/question-status'
import { normalizeApiError } from '@/services/client/errors'
import { questionService } from '@/services/endpoints/questions'
import { sessionService } from '@/services/endpoints/sessions'
import { usePageChrome } from '@/layouts/page-chrome'
import { paths } from '@/routes/paths'
import type { ApiError } from '@/types/api'
import type { Question, QuestionSort, QuestionStatus, QuestionStatusFilter } from '@/types/question'
import type { ClassSession } from '@/types/session'

export function ProfessorSessionPage() {
  const { sessionId: rawId = '' } = useParams()
  const sessionId = Number(rawId)

  const [session, setSession] = useState<ClassSession | null>(null)
  const [notFound, setNotFound] = useState(false)
  const [loadError, setLoadError] = useState<ApiError | null>(null)
  const [loading, setLoading] = useState(true)
  const [closing, setClosing] = useState(false)
  const [sort, setSort] = useState<QuestionSort>('votes')
  const [filter, setFilter] = useState<QuestionStatusFilter>('all')
  const [projecting, setProjecting] = useState(false)
  const [updatingId, setUpdatingId] = useState<number | null>(null)
  const closeProjector = useCallback(() => setProjecting(false), [])
  const [searchParams, setSearchParams] = useSearchParams()
  const tab = searchParams.get('aba') === 'codigo' ? 'codigo' : 'duvidas'

  const loadSession = useCallback(async () => {
    setLoading(true)
    setLoadError(null)
    try {
      const sessions = await sessionService.listMine()
      const found = sessions.find((item) => item.id === sessionId) ?? null
      setSession(found)
      setNotFound(!found)
    } catch (err) {
      setLoadError(normalizeApiError(err))
    } finally {
      setLoading(false)
    }
  }, [sessionId])

  useEffect(() => {
    void loadSession()
  }, [loadSession])

  // Sempre busca todas e filtra aqui, para mostrar a contagem de cada estado.
  const { questions, isLoading, isRefreshing, error, lastUpdatedAt, refresh, updateQuestion } = useSessionQuestions({
    sessionId: session?.id ?? null,
    sort,
  })

  const counts = useMemo(() => {
    const result: Record<QuestionStatusFilter, number> = {
      all: questions.length,
      aberta: 0,
      visualizada: 0,
      resolvida: 0,
    }
    for (const question of questions) result[question.status] += 1
    return result
  }, [questions])

  usePageChrome(
    [{ label: 'Minhas sessões', to: paths.professorHome }, { label: session?.title ?? 'Sessão' }],
    session
      ? {
          value: tab,
          options: [
            { value: 'duvidas', label: 'Dúvidas', count: questions.length },
            { value: 'codigo', label: 'Código da aula' },
          ],
          onChange: (next: string) => setSearchParams(next === 'codigo' ? { aba: 'codigo' } : {}, { replace: true }),
        }
      : null,
  )

  const visible = filter === 'all' ? questions : questions.filter((question) => question.status === filter)
  const filterOptions = [
    { value: 'all' as const, label: counts.all === 1 ? 'dúvida' : 'todas', count: counts.all },
    ...QUESTION_STATUS_ORDER.map((status) => {
      const singular = QUESTION_STATUS[status].label.toLowerCase()
      return { value: status, label: counts[status] === 1 ? singular : `${singular}s`, count: counts[status] }
    }),
  ]

  const handleStatusChange = async (question: Question, status: QuestionStatus) => {
    if (!session) return
    setUpdatingId(question.id)
    updateQuestion(question.id, { status })
    try {
      const updated = await questionService.updateStatus(session.id, question.id, status)
      updateQuestion(question.id, updated)
    } catch (err) {
      updateQuestion(question.id, { status: question.status })
      toast.error(normalizeApiError(err).message)
    } finally {
      setUpdatingId(null)
    }
  }

  const handleClose = async () => {
    if (!session) return
    setClosing(true)
    try {
      setSession(await sessionService.close(session.id))
      toast.success('Sessão encerrada. Os estudantes não podem mais enviar dúvidas.')
    } catch (err) {
      toast.error(normalizeApiError(err).message)
    } finally {
      setClosing(false)
    }
  }

  if (loading && !session) return <FullPageLoader label="Abrindo sessão…" />

  if (notFound || !Number.isInteger(sessionId)) {
    return (
      <EmptyState
        icon={SearchX}
        title="Sessão não encontrada"
        description="Esta sessão não existe ou foi criada por outro professor."
        action={
          <Button asChild variant="outline">
            <Link to={paths.professorHome}>Ver suas sessões</Link>
          </Button>
        }
        className="mt-8"
      />
    )
  }

  if (loadError || !session) {
    return <RequestErrorAlert error={loadError} onRetry={loadSession} retrying={loading} className="mt-8" />
  }

  return (
    <div className="grid gap-5">
      {projecting && <ProjectorView title={session.title} joinCode={session.join_code} onClose={closeProjector} />}

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-2 text-sm text-muted-foreground">
          <SessionStateBadge active={session.is_active} />
          <span title={formatDateTime(session.created_at)}>Criada {formatRelativeTime(session.created_at)}</span>
          <span>
            Código <span className="font-mono font-semibold text-foreground">{session.join_code}</span>
          </span>
        </div>
        {session.is_active && (
          <div className="flex flex-wrap gap-2">
            <Button variant="outline" onClick={() => setProjecting(true)}>
              <Maximize2 aria-hidden="true" />
              Projetar código
            </Button>
            <CloseSessionButton size="default" pending={closing} onConfirm={handleClose} />
          </div>
        )}
      </div>

      {tab === 'codigo' ? (
        <JoinCodeTab joinCode={session.join_code} active={session.is_active} />
      ) : (
        <section className="grid min-w-0 content-start gap-3" aria-label="Dúvidas da turma">
          <OfflineNotice error={questions.length > 0 ? error : null} onRetry={refresh} retrying={isRefreshing} />

          {error && questions.length === 0 && !isLoading ? (
            <RequestErrorAlert error={error} onRetry={refresh} retrying={isRefreshing} />
          ) : (
            <ListBox
              header={
                <>
                  <FilterTabs
                    value={filter}
                    options={filterOptions}
                    onChange={setFilter}
                    ariaLabel="Filtrar por estado"
                  />
                  <div className="flex shrink-0 items-center">
                    <SortMenu value={sort} onChange={setSort} />
                    <RefreshButton onRefresh={refresh} isRefreshing={isRefreshing} lastUpdatedAt={lastUpdatedAt} />
                  </div>
                </>
              }
            >
              {isLoading ? (
                <QuestionListSkeleton />
              ) : visible.length === 0 ? (
                <EmptyState
                  bare
                  icon={Inbox}
                  title={filter === 'all' ? 'Nenhuma dúvida por enquanto' : 'Nada neste filtro'}
                  description={
                    filter === 'all'
                      ? 'As dúvidas enviadas pela turma aparecem aqui sozinhas, sem precisar recarregar.'
                      : 'Escolha outro filtro para ver as demais dúvidas.'
                  }
                />
              ) : (
                <QuestionList>
                  {visible.map((question) => (
                    <li key={question.id}>
                      <QuestionRow
                        question={question}
                        vote={<VoteButton readOnly count={question.votes_count} voted={false} />}
                        actions={
                          <StatusControl
                            value={question.status}
                            pending={updatingId === question.id}
                            onChange={(status) => void handleStatusChange(question, status)}
                            questionLabel={question.content.slice(0, 60)}
                          />
                        }
                      />
                    </li>
                  ))}
                </QuestionList>
              )}
            </ListBox>
          )}
        </section>
      )}
    </div>
  )
}
