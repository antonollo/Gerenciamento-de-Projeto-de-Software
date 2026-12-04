import { Skeleton } from '@/components/ui/skeleton'

export function QuestionListSkeleton({ rows = 3 }: { rows?: number }) {
  return (
    <div className="divide-y" aria-busy="true" aria-label="Carregando dúvidas">
      {Array.from({ length: rows }, (_, index) => (
        <div key={index} className="grid grid-cols-[4.5rem_1fr] gap-4 px-4 py-4 sm:grid-cols-[5.5rem_1fr] sm:px-5">
          <div className="flex flex-col items-center gap-2">
            <Skeleton className="size-9 rounded-full" />
            <Skeleton className="h-4 w-6" />
          </div>
          <div className="grid content-start gap-2">
            <Skeleton className="h-4 w-11/12" />
            <Skeleton className="h-4 w-2/3" />
            <Skeleton className="ml-auto h-3 w-40" />
          </div>
        </div>
      ))}
    </div>
  )
}
