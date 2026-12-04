import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

export function AuthTitle({ children }: { children: ReactNode }) {
  return <h1 className="mb-4 text-center text-2xl font-light tracking-tight">{children}</h1>
}

/** Caixa cinza do formulário. */
export function AuthPanel({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn('rounded-md border bg-muted p-4 sm:p-5', className)}>{children}</div>
}

/** Caixa secundária abaixo do formulário (ex.: "Ainda não tem conta?"). */
export function AuthAside({ children }: { children: ReactNode }) {
  return <div className="mt-4 rounded-md border px-4 py-4 text-center text-sm">{children}</div>
}
