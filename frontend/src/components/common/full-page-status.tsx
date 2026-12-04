import { Loader2, RotateCw, WifiOff } from 'lucide-react'
import { BrandMark } from '@/components/common/brand'
import { Button } from '@/components/ui/button'

export function FullPageLoader({ label = 'Carregando…' }: { label?: string }) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-4 p-6" role="status" aria-live="polite">
      <BrandMark className="size-10" />
      <div className="flex items-center gap-2 text-sm text-muted-foreground">
        <Loader2 className="size-4 animate-spin" aria-hidden="true" />
        {label}
      </div>
    </div>
  )
}

interface FullPageOfflineProps {
  message: string
  onRetry: () => void
  onLogout?: () => void
}

export function FullPageOffline({ message, onRetry, onLogout }: FullPageOfflineProps) {
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-5 p-6 text-center">
      <div className="flex size-12 items-center justify-center rounded-full bg-muted">
        <WifiOff className="size-5 text-muted-foreground" aria-hidden="true" />
      </div>
      <div className="grid max-w-sm gap-1.5">
        <h1 className="text-lg font-semibold">Sem conexão com o servidor</h1>
        <p className="text-sm text-muted-foreground">{message}</p>
      </div>
      <div className="flex flex-wrap justify-center gap-2">
        <Button onClick={onRetry}>
          <RotateCw aria-hidden="true" />
          Tentar novamente
        </Button>
        {onLogout && (
          <Button variant="ghost" onClick={onLogout}>
            Sair da conta
          </Button>
        )}
      </div>
    </div>
  )
}
