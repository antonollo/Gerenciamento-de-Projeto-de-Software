import { ChevronDown } from 'lucide-react'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuLabel,
  DropdownMenuRadioGroup,
  DropdownMenuRadioItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import type { QuestionSort } from '@/types/question'

const LABELS: Record<QuestionSort, string> = {
  votes: 'Mais apoiadas',
  recent: 'Mais recentes',
}

/** Menu "Ordenar ▾" no cabeçalho da lista, como o "Sort" das listas do GitHub. */
export function SortMenu({ value, onChange }: { value: QuestionSort; onChange: (value: QuestionSort) => void }) {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger className="inline-flex h-8 cursor-pointer items-center gap-1 rounded-md px-2 text-sm text-muted-foreground outline-none hover:bg-accent hover:text-foreground data-[state=open]:bg-accent max-sm:h-10">
        <span className="max-sm:sr-only">Ordenar:</span>{' '}
        <span className="font-semibold text-foreground">{LABELS[value]}</span>
        <ChevronDown className="size-4" aria-hidden="true" />
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="min-w-48">
        <DropdownMenuLabel className="text-xs font-semibold text-muted-foreground">Ordenar dúvidas</DropdownMenuLabel>
        <DropdownMenuSeparator />
        <DropdownMenuRadioGroup value={value} onValueChange={(next) => onChange(next as QuestionSort)}>
          {(Object.keys(LABELS) as QuestionSort[]).map((key) => (
            <DropdownMenuRadioItem key={key} value={key}>
              {LABELS[key]}
            </DropdownMenuRadioItem>
          ))}
        </DropdownMenuRadioGroup>
      </DropdownMenuContent>
    </DropdownMenu>
  )
}
