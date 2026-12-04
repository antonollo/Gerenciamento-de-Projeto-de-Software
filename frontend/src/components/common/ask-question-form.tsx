import { useState, type FormEvent, type KeyboardEvent } from 'react'
import { EyeOff, Loader2 } from 'lucide-react'
import { RequestErrorAlert } from '@/components/common/request-error-alert'
import { Button } from '@/components/ui/button'
import { Textarea } from '@/components/ui/textarea'
import { questionDraft } from '@/lib/recent-session'
import { cn } from '@/lib/utils'
import { normalizeApiError } from '@/services/client/errors'
import { questionService } from '@/services/endpoints/questions'
import type { ApiError } from '@/types/api'
import { QUESTION_CONTENT_MAX, QUESTION_CONTENT_MIN, type Question } from '@/types/question'

interface AskQuestionFormProps {
  sessionId: number
  disabled?: boolean
  onCreated: (question: Question) => void
  onSessionClosed: () => void
}

/** Caixa de envio no formato da caixa de comentário do GitHub. */
export function AskQuestionForm({ sessionId, disabled, onCreated, onSessionClosed }: AskQuestionFormProps) {
  const [content, setContent] = useState(() => questionDraft.get(sessionId))
  const [pending, setPending] = useState(false)
  const [error, setError] = useState<ApiError | null>(null)

  const length = content.trim().length
  const [attempted, setAttempted] = useState(false)
  const tooShort = (attempted || length > 0) && length < QUESTION_CONTENT_MIN
  const canSubmit = !disabled && !pending && length >= QUESTION_CONTENT_MIN && length <= QUESTION_CONTENT_MAX

  const updateContent = (value: string) => {
    setContent(value)
    questionDraft.set(sessionId, value)
  }

  const submit = async () => {
    setAttempted(true)
    if (!canSubmit) return
    setPending(true)
    setError(null)
    try {
      const created = await questionService.create(sessionId, { content })
      // Só limpa o texto depois da confirmação do servidor (201).
      setContent('')
      setAttempted(false)
      questionDraft.clear(sessionId)
      onCreated(created)
    } catch (err) {
      const apiError = normalizeApiError(err)
      if (apiError.status === 409) onSessionClosed()
      setError(apiError)
    } finally {
      setPending(false)
    }
  }

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    void submit()
  }

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && (event.ctrlKey || event.metaKey)) {
      event.preventDefault()
      void submit()
    }
  }

  return (
    <form onSubmit={handleSubmit} className="grid gap-3">
      <div className="overflow-hidden rounded-md border focus-within:border-ring focus-within:outline-2 focus-within:-outline-offset-1 focus-within:outline-ring">
        <div className="flex items-center justify-between gap-3 border-b bg-muted px-3 py-2">
          <label htmlFor="question-content" className="text-sm font-semibold">
            Sua dúvida
          </label>
          <span
            id="question-counter"
            className={cn('text-xs tabular-nums text-muted-foreground', tooShort && 'text-destructive')}
          >
            {tooShort ? `Mínimo de ${QUESTION_CONTENT_MIN} caracteres` : `${content.length}/${QUESTION_CONTENT_MAX}`}
          </span>
        </div>
        <Textarea
          id="question-content"
          value={content}
          onChange={(event) => updateContent(event.target.value)}
          onKeyDown={handleKeyDown}
          maxLength={QUESTION_CONTENT_MAX}
          placeholder="Escreva o que você não entendeu…"
          disabled={disabled || pending}
          aria-describedby="question-anonymity question-counter"
          aria-invalid={tooShort || undefined}
          className="min-h-28 resize-y rounded-none border-0 px-3 py-3 focus-visible:outline-none"
        />
        <div className="flex flex-wrap items-center justify-between gap-3 border-t px-3 py-2.5">
          <p id="question-anonymity" className="flex items-center gap-2 text-[0.8125rem] text-muted-foreground">
            <EyeOff className="size-4 shrink-0" aria-hidden="true" />
            Enviada sem seu nome. Ninguém vê quem perguntou, nem o professor.
          </p>
          <Button type="submit" disabled={disabled || pending} className="ml-auto">
            {pending && <Loader2 className="animate-spin" aria-hidden="true" />}
            {pending ? 'Enviando…' : 'Enviar dúvida'}
          </Button>
        </div>
      </div>
      <RequestErrorAlert error={error} onRetry={submit} retrying={pending} />
    </form>
  )
}
