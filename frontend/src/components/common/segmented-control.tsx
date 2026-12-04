import { useRef, type KeyboardEvent, type ReactNode } from 'react'
import { cn } from '@/lib/utils'

export interface SegmentedOption<T extends string> {
  value: T
  label: ReactNode
  count?: number
}

interface SegmentedControlProps<T extends string> {
  value: T
  options: SegmentedOption<T>[]
  onChange: (value: T) => void
  ariaLabel: string
  className?: string
  /** `tabs`: abas sublinhadas (UnderlineNav) · `buttons`: grupo de botões emendados (SegmentedControl). */
  variant?: 'tabs' | 'buttons'
}

/** Contador no estilo do GitHub (ao lado do rótulo da aba). */
export function Counter({ value, className }: { value: number; className?: string }) {
  return (
    <span
      className={cn(
        'inline-flex min-w-5 items-center justify-center rounded-full bg-[#818b981f] px-1.5 text-xs leading-5 font-medium tabular-nums text-foreground',
        className,
      )}
    >
      {value}
    </span>
  )
}

/** Grupo de opções exclusivas (radiogroup), navegável com as setas do teclado. */
export function SegmentedControl<T extends string>({
  value,
  options,
  onChange,
  ariaLabel,
  className,
  variant = 'tabs',
}: SegmentedControlProps<T>) {
  const refs = useRef<Array<HTMLButtonElement | null>>([])

  const handleKeyDown = (event: KeyboardEvent<HTMLButtonElement>, index: number) => {
    const forward = event.key === 'ArrowRight' || event.key === 'ArrowDown'
    const backward = event.key === 'ArrowLeft' || event.key === 'ArrowUp'
    if (!forward && !backward) return
    event.preventDefault()
    const next = (index + (forward ? 1 : -1) + options.length) % options.length
    onChange(options[next].value)
    refs.current[next]?.focus()
  }

  return (
    <div
      role="radiogroup"
      aria-label={ariaLabel}
      className={cn(
        'flex max-w-full',
        variant === 'tabs'
          ? 'items-stretch gap-2 overflow-x-auto border-b'
          : 'w-full gap-0.5 rounded-md bg-[#eff2f5] p-0.5 sm:inline-flex sm:w-fit dark:bg-[#212830]',
        className,
      )}
    >
      {options.map((option, index) => {
        const selected = option.value === value
        return (
          <button
            key={option.value}
            ref={(node) => {
              refs.current[index] = node
            }}
            type="button"
            role="radio"
            aria-checked={selected}
            tabIndex={selected ? 0 : -1}
            onClick={() => onChange(option.value)}
            onKeyDown={(event) => handleKeyDown(event, index)}
            className={cn(
              'relative inline-flex shrink-0 cursor-pointer items-center justify-center gap-2 text-sm whitespace-nowrap transition-colors outline-none [&_svg]:size-4',
              variant === 'tabs'
                ? cn(
                    'h-11 px-2 after:absolute after:inset-x-0 after:-bottom-px after:h-0.5 after:rounded-full',
                    selected
                      ? 'font-semibold text-foreground after:bg-primary'
                      : 'text-muted-foreground hover:text-foreground',
                  )
                : cn(
                    'h-8 min-w-0 flex-1 rounded-[5px] border px-3 sm:flex-none',
                    selected
                      ? 'border-border bg-background font-semibold text-foreground shadow-[0_1px_0_rgba(31,35,40,0.04)]'
                      : 'border-transparent text-muted-foreground hover:bg-background/60 hover:text-foreground',
                  ),
            )}
          >
            <span
              className={cn(
                'inline-flex items-center gap-2',
                variant === 'tabs' && !selected && 'rounded-md px-2 py-1 hover:bg-accent',
                variant === 'tabs' && selected && 'px-2 py-1',
              )}
            >
              {option.label}
              {option.count !== undefined && <Counter value={option.count} />}
            </span>
          </button>
        )
      })}
    </div>
  )
}
