import { useCallback, useEffect, useState, type ReactNode } from 'react'
import { ArrowBigUp, Check, EyeOff, Lock, MessageCircleQuestion, SearchX, type LucideIcon } from 'lucide-react'
import { Link, useParams } from 'react-router'
import { toast } from 'sonner'
import { AskQuestionForm } from '@/components/common/ask-question-form'
import { EmptyState } from '@/components/common/empty-state'
import { FullPageLoader } from '@/components/common/full-page-status'
import { ListBox } from '@/components/common/list-box'
import { QuestionList, QuestionRow } from '@/components/common/question-row'
import { QuestionListSkeleton } from '@/components/common/question-list-skeleton'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { SessionStateBadge } from '@/components/common/session-state-badge'
import { SideBox } from '@/components/common/side-box'
import { SortMenu } from '@/components/common/sort-menu'
import { OfflineNotice, RefreshButton } from '@/components/common/sync-status'
import { VoteButton } from '@/components/common/vote-button'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { useSessionQuestions } from '@/hooks/use-session-questions'
import { recentSession } from '@/lib/recent-session'
import { normalizeApiError } from '@/services/client/errors'
import { questionService } from '@/services/endpoints/questions'
import { sessionService } from '@/services/endpoints/sessions'
import { usePageChrome } from '@/layouts/page-chrome'
import { paths } from '@/routes/paths'
import type { ApiError } from '@/types/api'
import type { Question, QuestionSort } from '@/types/question'
import type { SessionJoin } from '@/types/session'

export function StudentSessionPage() {
  const { joinCode = '' } = useParams()
  const [session, setSession] = useState<SessionJoin | null>(null)
  const [loadError, setLoadError] = useState<ApiError | null>(null)
  const [loading, setLoading] = useState(true)
  const [closed, setClosed] = useState(false)
  const [sort, setSort] = useState<QuestionSort>('votes')
  const [votingId, setVotingId] = useState<number | null>(null)

  const loadSession = useCallback(async () => {
    setLoading(true)
    setLoadError(null)
    try {
      const data = await sessionService.join(joinCode)
      setSession(data)
      setClosed(!data.is_active)
      recentSession.set({ joinCode: data.join_code, title: data.title })
    } catch (err) {
      const apiError = normalizeApiError(err)
      if (apiError.status === 404 || apiError.status === 410) recentSession.clear()
      setLoadError(apiError)
    } finally {
      setLoading(false)
    }
  }, [joinCode])

  useEffect(() => {
    void loadSession()
  }, [loadSession])

  const { questions, isLoading, isRefreshing, error, lastUpdatedAt, refresh, updateQuestion, addQuestion } =
    useSessionQuestions({ sessionId: session?.id ?? null, sort })

  const markClosed = useCallback(() => setClosed(true), [])

  usePageChrome([{ label: 'Entrar em uma aula', to: paths.studentHome }, { label: session?.title ?? joinCode }])

  const handleCreated = (question: Question) => {
    addQuestion(question)
    toast.success('Dúvida enviada de forma anônima.')
    void refresh()
  }

  const handleVote = async (question: Question) => {
    if (!session || votingId !== null) return
    setVotingId(question.id)
    // Atualização otimista; o servidor confirma a contagem real.
    updateQuestion(question.id, {
      has_voted: !question.has_voted,
      votes_count: question.votes_count + (question.has_voted ? -1 : 1),
    })
    try {
      const result = await questionService.toggleVote(session.id, question.id)
      updateQuestion(question.id, { has_voted: result.has_voted, votes_count: result.votes_count })
      void refresh()
    } catch (err) {
      updateQuestion(question.id, { has_voted: question.has_voted, votes_count: question.votes_count })
      const apiError = normalizeApiError(err)
      if (apiError.status === 409) markClosed()
      toast.error(apiError.message)
    } finally {
      setVotingId(null)
    }
  }

  if (loading && !session) return <FullPageLoader label="Entrando na sessão…" />

  if (loadError || !session) {
    const notFound = loadError?.status === 404 || loadError?.status === 422
    const ended = loadError?.status === 410
    return (
      <div className="mx-auto grid w-full max-w-lg gap-4 pt-8">
        {notFound || ended ? (
          <EmptyState
            icon={ended ? Lock : SearchX}
            title={ended ? 'Sessão encerrada' : 'Sessão não encontrada'}
            description={
              ended
                ? 'O professor já encerrou esta sessão. Peça o código da aula atual.'
                : `Não existe sessão ativa com o código ${joinCode}.`
            }
            action={
              <Button asChild variant="outline">
                <Link to={paths.studentHome}>Digitar outro código</Link>
              </Button>
            }
          />
        ) : (
          <RequestErrorAlert error={loadError} onRetry={loadSession} retrying={loading} />
        )}
      </div>
    )
  }

  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-8 lg:grid-cols-[minmax(0,1fr)_17rem]">
      <div className="grid min-w-0 content-start gap-5">
        <div className="flex flex-wrap items-center gap-x-3 gap-y-2 text-sm text-muted-foreground">
          <SessionStateBadge active={!closed} />
          <span>
            Código <span className="font-mono font-semibold text-foreground">{session.join_code}</span>
          </span>
        </div>

        {closed ? (
          <Alert>
            <Lock />
            <AlertTitle>Sessão encerrada</AlertTitle>
            <AlertDescription>
              O professor encerrou a sessão. Você ainda pode ler as dúvidas, mas não pode enviar nem apoiar.
            </AlertDescription>
          </Alert>
        ) : (
          <AskQuestionForm
            sessionId={session.id}
            disabled={closed}
            onCreated={handleCreated}
            onSessionClosed={markClosed}
          />
        )}

        <section className="grid grid-cols-[minmax(0,1fr)] gap-3" aria-label="Dúvidas da turma">
          <OfflineNotice error={questions.length > 0 ? error : null} onRetry={refresh} retrying={isRefreshing} />

          {error && questions.length === 0 && !isLoading ? (
            <RequestErrorAlert error={error} onRetry={refresh} retrying={isRefreshing} />
          ) : (
            <ListBox
              header={
                <>
                  <h2 className="text-sm font-semibold">
                    {questions.length} {questions.length === 1 ? 'dúvida' : 'dúvidas'}
                  </h2>
                  <div className="flex shrink-0 items-center">
                    <SortMenu value={sort} onChange={setSort} />
                    <RefreshButton onRefresh={refresh} isRefreshing={isRefreshing} lastUpdatedAt={lastUpdatedAt} />
                  </div>
                </>
              }
            >
              {isLoading ? (
                <QuestionListSkeleton />
              ) : questions.length === 0 ? (
                <EmptyState
                  bare
                  icon={MessageCircleQuestion}
                  title="Nenhuma dúvida ainda"
                  description="Seja a primeira pessoa a perguntar. Ninguém vai saber que foi você."
                />
              ) : (
                <QuestionList>
                  {questions.map((question) => (
                    <li key={question.id}>
                      <QuestionRow
                        question={question}
                        vote={
                          <VoteButton
                            count={question.votes_count}
                            voted={question.has_voted}
                            onToggle={() => void handleVote(question)}
                            pending={votingId === question.id}
                            disabled={closed}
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
      </div>

      <aside className="content-start max-lg:hidden">
        <SideBox title="Como funciona">
          <ul className="grid gap-3 py-1">
            <HowItWorksItem icon={EyeOff}>Ninguém vê quem enviou a dúvida, nem o professor.</HowItWorksItem>
            <HowItWorksItem icon={ArrowBigUp}>
              Apoie as dúvidas que você também tem. As mais apoiadas sobem na lista.
            </HowItWorksItem>
            <HowItWorksItem icon={Check}>O professor marca cada dúvida como visualizada ou resolvida.</HowItWorksItem>
          </ul>
        </SideBox>
      </aside>
    </div>
  )
}

function HowItWorksItem({ icon: Icon, children }: { icon: LucideIcon; children: ReactNode }) {
  return (
    <li className="flex gap-2.5">
      <Icon className="mt-0.5 size-4 shrink-0 text-muted-foreground" aria-hidden="true" />
      <span>{children}</span>
    </li>
  )
}
