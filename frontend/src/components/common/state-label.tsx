import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

export type StateLabelTone = 'neutral' | 'attention' | 'success' | 'muted'

const TONES: Record<StateLabelTone, string> = {
  neutral: 'border-border text-muted-foreground',
  attention: 'border-status-seen/50 text-status-seen',
  success: 'border-transparent bg-primary text-primary-foreground',
  muted: 'border-transparent bg-[#59636e] text-white dark:bg-[#656c76]',
}

/** Selo único de estado (mesma altura, raio e tipo em todo o app), como o Label do GitHub. */
export function StateLabel({
  tone,
  icon,
  children,
  title,
  className,
}: {
  tone: StateLabelTone
  icon?: ReactNode
  children: ReactNode
  title?: string
  className?: string
}) {
  return (
    <span
      title={title}
      className={cn(
        'inline-flex h-[22px] w-fit shrink-0 items-center gap-1 rounded-md border px-2 text-xs leading-none font-medium whitespace-nowrap [&_svg]:size-3',
        TONES[tone],
        className,
      )}
    >
      {icon}
      {children}
    </span>
  )
}
