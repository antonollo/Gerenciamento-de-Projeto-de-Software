import { Check, Eye, MoreHorizontal, RotateCcw, type LucideIcon } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from '@/components/ui/dropdown-menu'
import type { QuestionStatus } from '@/types/question'

interface Action {
  to: QuestionStatus
  label: string
  icon: LucideIcon
}

/** Ação principal de cada estado (a próxima etapa natural) e as demais no menu "⋯". */
const PRIMARY: Partial<Record<QuestionStatus, Action>> = {
  aberta: { to: 'visualizada', label: 'Marcar como visualizada', icon: Eye },
  visualizada: { to: 'resolvida', label: 'Marcar como resolvida', icon: Check },
}

const MORE: Record<QuestionStatus, Action[]> = {
  aberta: [{ to: 'resolvida', label: 'Marcar como resolvida', icon: Check }],
  visualizada: [{ to: 'aberta', label: 'Voltar para aberta', icon: RotateCcw }],
  resolvida: [
    { to: 'aberta', label: 'Reabrir dúvida', icon: RotateCcw },
    { to: 'visualizada', label: 'Voltar para visualizada', icon: Eye },
  ],
}

interface StatusControlProps {
  value: QuestionStatus
  onChange: (status: QuestionStatus) => void
  questionLabel: string
  pending?: boolean
}

/** Ações do professor sobre a dúvida, no formato das ações de linha do Slido/AhaSlides. */
export function StatusControl({ value, onChange, questionLabel, pending }: StatusControlProps) {
  const primary = PRIMARY[value]

  return (
    <div className="flex items-center gap-1.5" role="group" aria-label={`Ações para a dúvida: ${questionLabel}`}>
      {primary && (
        <Button size="sm" variant="outline" disabled={pending} onClick={() => onChange(primary.to)}>
          <primary.icon aria-hidden="true" />
          {primary.label}
        </Button>
      )}
      <DropdownMenu>
        <DropdownMenuTrigger asChild>
          <Button size="sm" variant="ghost" disabled={pending} aria-label="Mais ações" className="px-2 max-sm:w-10">
            <MoreHorizontal aria-hidden="true" />
          </Button>
        </DropdownMenuTrigger>
        <DropdownMenuContent align="end" className="min-w-52">
          {MORE[value].map(({ to, label, icon: Icon }) => (
            <DropdownMenuItem key={to} onSelect={() => onChange(to)}>
              <Icon aria-hidden="true" />
              {label}
            </DropdownMenuItem>
          ))}
        </DropdownMenuContent>
      </DropdownMenu>
    </div>
  )
}
