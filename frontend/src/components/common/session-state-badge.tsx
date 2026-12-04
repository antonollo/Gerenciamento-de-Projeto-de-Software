import { CircleCheck, CircleDot } from 'lucide-react'
import { StateLabel } from './state-label'

export function SessionStateBadge({ active, className }: { active: boolean; className?: string }) {
  return (
    <StateLabel
      tone={active ? 'success' : 'muted'}
      icon={active ? <CircleDot aria-hidden="true" /> : <CircleCheck aria-hidden="true" />}
      className={className}
    >
      {active ? 'Ao vivo' : 'Encerrada'}
    </StateLabel>
  )
}
