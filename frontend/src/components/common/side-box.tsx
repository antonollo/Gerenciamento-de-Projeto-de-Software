import type { ReactNode } from 'react'
import { cn } from '@/lib/utils'

/** Caixa lateral com cabeçalho cinza, no formato dos widgets laterais de fóruns. */
export function SideBox({ title, children, className }: { title: string; children: ReactNode; className?: string }) {
  return (
    <section className={cn('overflow-hidden rounded-md border', className)}>
      <h2 className="border-b bg-muted px-4 py-2.5 text-sm font-semibold">{title}</h2>
      <div className="px-4 py-3 text-sm">{children}</div>
    </section>
  )
}

/** Linha "rótulo / valor" dentro de uma SideBox. */
export function SideBoxRow({ label, children }: { label: string; children: ReactNode }) {
  return (
    <div className="flex items-center justify-between gap-3 py-1.5">
      <span className="text-muted-foreground">{label}</span>
      <span className="text-right font-medium">{children}</span>
    </div>
  )
}
