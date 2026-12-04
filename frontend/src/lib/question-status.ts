import { CheckCircle2, Circle, Eye, type LucideIcon } from 'lucide-react'
import type { QuestionStatus } from '@/types/question'

interface StatusConfig {
  label: string
  description: string
  icon: LucideIcon
  /** Classe de cor do ícone. */
  iconClassName: string
}

/** Cada estado combina ícone colorido e texto (não depende só da cor — US07). */
export const QUESTION_STATUS: Record<QuestionStatus, StatusConfig> = {
  aberta: {
    label: 'Aberta',
    description: 'Ainda não vista pelo professor',
    icon: Circle,
    iconClassName: 'text-muted-foreground',
  },
  visualizada: {
    label: 'Visualizada',
    description: 'O professor já viu esta dúvida',
    icon: Eye,
    iconClassName: 'text-status-seen',
  },
  resolvida: {
    label: 'Resolvida',
    description: 'Dúvida respondida em aula',
    icon: CheckCircle2,
    iconClassName: 'text-primary',
  },
}

export const QUESTION_STATUS_ORDER: QuestionStatus[] = ['aberta', 'visualizada', 'resolvida']
