import { RotateCw, WifiOff } from 'lucide-react'
import { Alert, AlertDescription } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { formatRelativeTime } from '@/lib/formatters'
import { cn } from '@/lib/utils'
import type { ApiError } from '@/types/api'

/** Botão de atualização manual da lista (a lista também se atualiza sozinha). */
export function RefreshButton({
  onRefresh,
  isRefreshing,
  lastUpdatedAt,
}: {
  onRefresh: () => void
  isRefreshing: boolean
  lastUpdatedAt: Date | null
}) {
  const title = lastUpdatedAt ? `Atualizar lista (atualizada ${formatRelativeTime(lastUpdatedAt)})` : 'Atualizar lista'
  return (
    <Button
      variant="ghost"
      size="sm"
      onClick={onRefresh}
      disabled={isRefreshing}
      aria-label={title}
      title={title}
      className="px-2 max-sm:w-10"
    >
      <RotateCw className={cn(isRefreshing && 'animate-spin')} aria-hidden="true" />
    </Button>
  )
}

/** Aviso quando a atualização automática falha; a última lista continua visível. */
export function OfflineNotice({
  error,
  onRetry,
  retrying,
}: {
  error: ApiError | null
  onRetry: () => void
  retrying: boolean
}) {
  if (!error) return null
  return (
    <Alert variant="destructive" className="py-2.5">
      <WifiOff />
      <AlertDescription className="flex flex-wrap items-center justify-between gap-2">
        <span>Sem conexão com o servidor. Mostrando a última lista carregada.</span>
        <Button variant="outline" size="sm" onClick={onRetry} disabled={retrying}>
          Tentar de novo
        </Button>
      </AlertDescription>
    </Alert>
  )
}
