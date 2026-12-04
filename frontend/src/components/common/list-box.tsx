import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

/** Caixa de lista com barra de cabeçalho cinza, no formato da lista de issues do GitHub. */
export function ListBox({
  header,
  children,
  className,
}: {
  header?: ReactNode
  children: ReactNode
  className?: string
}) {
  return (
    <div className={cn('overflow-hidden rounded-md border bg-card', className)}>
      {header && (
        <div className="flex items-center justify-between gap-3 border-b bg-muted px-3 py-1.5 sm:px-4">{header}</div>
      )}
      {children}
    </div>
  )
}

export interface FilterTabOption<T extends string> {
  value: T
  label: string
  count: number
  icon?: ReactNode
}

/** Filtros de texto no cabeçalho da lista (como "Open / Closed" do GitHub). */
export function FilterTabs<T extends string>({
  value,
  options,
  onChange,
  ariaLabel,
}: {
  value: T
  options: FilterTabOption<T>[]
  onChange: (value: T) => void
  ariaLabel: string
}) {
  return (
    <div role="radiogroup" aria-label={ariaLabel} className="-mx-1 flex max-w-full items-center overflow-x-auto">
      {options.map((option) => {
        const selected = option.value === value
        return (
          <button
            key={option.value}
            type="button"
            role="radio"
            aria-checked={selected}
            onClick={() => onChange(option.value)}
            className={cn(
              'inline-flex h-8 shrink-0 cursor-pointer items-center max-sm:h-10 gap-1.5 rounded-md px-2 text-sm whitespace-nowrap transition-colors hover:bg-accent [&_svg]:size-4',
              selected ? 'font-semibold text-foreground' : 'text-muted-foreground hover:text-foreground',
            )}
          >
            {option.icon}
            <span className="tabular-nums">{option.count}</span>
            {option.label}
          </button>
        )
      })}
    </div>
  )
}
