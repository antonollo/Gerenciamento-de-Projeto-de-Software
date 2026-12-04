import { cn } from '@/lib/utils'

interface VoteButtonProps {
  count: number
  voted: boolean
  onToggle?: () => void
  disabled?: boolean
  pending?: boolean
  /** Somente leitura (painel do professor). */
  readOnly?: boolean
}

function UpArrow({ filled }: { filled: boolean }) {
  return (
    <svg viewBox="0 0 24 24" aria-hidden="true" className="size-5">
      <path
        d="M12 5 4 15h16z"
        className={cn(filled ? 'fill-current' : 'fill-none stroke-current')}
        strokeWidth="1.8"
        strokeLinejoin="round"
      />
    </svg>
  )
}

/** Voto no estilo de fórum: seta para cima e a contagem logo abaixo. */
export function VoteButton({ count, voted, onToggle, disabled, pending, readOnly }: VoteButtonProps) {
  const label = `${count} ${count === 1 ? 'apoio' : 'apoios'}`

  if (readOnly) {
    return (
      <div className="flex flex-col items-center leading-none" aria-label={label}>
        <span className="text-lg font-semibold tabular-nums">{count}</span>
        <span className="mt-1 text-xs text-muted-foreground">{count === 1 ? 'apoio' : 'apoios'}</span>
      </div>
    )
  }

  return (
    <div className="flex flex-col items-center gap-0.5">
      <button
        type="button"
        onClick={onToggle}
        disabled={disabled || pending}
        aria-pressed={voted}
        aria-label={voted ? `Remover apoio (${label})` : `Apoiar dúvida (${label})`}
        title={voted ? 'Remover apoio' : 'Apoiar esta dúvida'}
        className={cn(
          'flex size-11 cursor-pointer items-center sm:size-9 justify-center rounded-full border transition-colors outline-none focus-visible:ring-[3px] focus-visible:ring-ring/50 disabled:cursor-not-allowed disabled:opacity-50',
          voted
            ? 'border-primary bg-primary text-primary-foreground hover:bg-primary/90'
            : 'border-input bg-background text-muted-foreground hover:border-primary hover:bg-primary/5 hover:text-primary',
        )}
      >
        <UpArrow filled={voted} />
      </button>
      <span className={cn('text-base font-semibold tabular-nums', voted && 'text-primary')} aria-hidden="true">
        {count}
      </span>
    </div>
  )
}
