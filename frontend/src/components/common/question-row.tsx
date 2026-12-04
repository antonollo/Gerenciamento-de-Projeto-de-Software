import type { ReactNode } from 'react'
import { formatRelativeTime } from '@/lib/formatters'
import { cn } from '@/lib/utils'
import type { Question } from '@/types/question'
import { QuestionStatusBadge } from './question-status-badge'

interface QuestionRowProps {
  question: Question
  /** Seta de voto (estudante) ou contagem (professor), na coluna da esquerda. */
  vote: ReactNode
  /** Controles na linha do horário (ex.: mudar estado, no painel do professor). */
  actions?: ReactNode
  className?: string
}

/** Linha de dúvida no formato de fórum: votos à esquerda, texto, estado e horário à direita. */
export function QuestionRow({ question, vote, actions, className }: QuestionRowProps) {
  return (
    <article
      className={cn(
        'grid grid-cols-[3.25rem_minmax(0,1fr)] gap-x-3 px-3 py-4 sm:grid-cols-[4.5rem_minmax(0,1fr)] sm:gap-x-4 sm:px-4',
        className,
      )}
    >
      <div className="flex justify-center pt-0.5">{vote}</div>

      <div className="grid min-w-0 content-start gap-2.5">
        <p className="text-[0.95rem] leading-relaxed break-words whitespace-pre-line">{question.content}</p>
        <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
          <QuestionStatusBadge status={question.status} />
          <p className="text-xs text-muted-foreground">
            Anônima · <time dateTime={question.created_at}>{formatRelativeTime(question.created_at)}</time>
          </p>
          {actions && <div className="ml-auto">{actions}</div>}
        </div>
      </div>
    </article>
  )
}

/** Lista de dúvidas: linhas separadas por divisórias (use dentro de um ListBox). */
export function QuestionList({ children, className }: { children: ReactNode; className?: string }) {
  return <ul className={cn('divide-y', className)}>{children}</ul>
}
