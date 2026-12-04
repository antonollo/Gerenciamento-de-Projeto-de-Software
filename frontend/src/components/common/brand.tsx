import { Link } from 'react-router'
import { cn } from '@/lib/utils'

interface BrandProps {
  to?: string
  className?: string
  /** `inverse`: para fundo verde (cabeçalho do app). */
  tone?: 'default' | 'inverse'
}

export function BrandMark({ className, tone = 'default' }: { className?: string; tone?: BrandProps['tone'] }) {
  const inverse = tone === 'inverse'
  return (
    <svg viewBox="0 0 32 32" aria-hidden="true" className={cn('size-8', className)}>
      <rect width="32" height="32" rx="10" className={inverse ? 'fill-white' : 'fill-brand'} />
      <path
        d="M8.5 11A3 3 0 0 1 11.5 8h9a3 3 0 0 1 3 3v6.5a3 3 0 0 1-3 3h-5.2l-4.4 3.6c-.6.5-1.4 0-1.4-.7v-2.9a3 3 0 0 1-1-2.2z"
        className={inverse ? 'fill-brand' : 'fill-brand-foreground'}
      />
      <path
        d="M13 14.25h6M13 17h3.5"
        strokeWidth="1.8"
        strokeLinecap="round"
        className={inverse ? 'stroke-white' : 'stroke-brand'}
      />
    </svg>
  )
}

export function Brand({ to = '/', className, tone = 'default' }: BrandProps) {
  const inverse = tone === 'inverse'
  return (
    <Link
      to={to}
      className={cn(
        'inline-flex items-center gap-2 rounded-lg outline-none focus-visible:ring-[3px]',
        inverse ? 'focus-visible:ring-white/60' : 'focus-visible:ring-ring/50',
        className,
      )}
    >
      <BrandMark className="size-8" tone={tone} />
      <span className={cn('text-base font-bold tracking-tight', inverse ? 'text-white' : 'text-foreground')}>
        Dúvidas em Aula
      </span>
    </Link>
  )
}
