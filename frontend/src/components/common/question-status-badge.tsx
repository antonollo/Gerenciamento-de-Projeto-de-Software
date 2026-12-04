import { Check, Circle, Eye } from 'lucide-react'
import { QUESTION_STATUS } from '@/lib/question-status'
import type { QuestionStatus } from '@/types/question'
import { StateLabel, type StateLabelTone } from './state-label'

const TONE: Record<QuestionStatus, StateLabelTone> = {
  aberta: 'neutral',
  visualizada: 'attention',
  resolvida: 'success',
}

const ICON = {
  aberta: <Circle aria-hidden="true" />,
  visualizada: <Eye aria-hidden="true" />,
  resolvida: <Check strokeWidth={3} aria-hidden="true" />,
}

export function QuestionStatusBadge({ status, className }: { status: QuestionStatus; className?: string }) {
  return (
    <StateLabel
      tone={TONE[status]}
      icon={ICON[status]}
      title={QUESTION_STATUS[status].description}
      className={className}
    >
      {QUESTION_STATUS[status].label}
    </StateLabel>
  )
}
