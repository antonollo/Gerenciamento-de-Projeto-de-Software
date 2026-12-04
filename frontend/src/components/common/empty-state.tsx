import type { ReactNode } from 'react'
import type { LucideIcon } from 'lucide-react'
import { cn } from '@/lib/utils'

interface EmptyStateProps {
  /** Sem borda própria (quando já está dentro de uma caixa). */
  bare?: boolean
  icon: LucideIcon
  title: string
  description?: ReactNode
  action?: ReactNode
  className?: string
}

/** Estado vazio no formato do "blankslate" do GitHub. */
export function EmptyState({ icon: Icon, title, description, action, bare, className }: EmptyStateProps) {
  return (
    <div
      className={cn(
        'flex flex-col items-center justify-center gap-2 px-6 py-12 text-center',
        !bare && 'rounded-md border',
        className,
      )}
    >
      <Icon className="mb-2 size-7 text-muted-foreground" strokeWidth={1.5} aria-hidden="true" />
      <p className="text-lg font-semibold">{title}</p>
      {description && <p className="max-w-sm text-sm text-muted-foreground">{description}</p>}
      {action && <div className="mt-3">{action}</div>}
    </div>
  )
}
