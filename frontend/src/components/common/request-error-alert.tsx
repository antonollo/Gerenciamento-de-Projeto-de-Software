import { CircleAlert, RotateCw, WifiOff } from 'lucide-react'
import { Alert, AlertDescription, AlertTitle } from '@/components/ui/alert'
import { Button } from '@/components/ui/button'
import { isConnectionError } from '@/services/client/errors'
import type { ApiError } from '@/types/api'

interface RequestErrorAlertProps {
  error: ApiError | null
  onRetry?: () => void
  retrying?: boolean
  className?: string
}

/** Mostra o erro de uma ação; em falhas de conexão, oferece tentar de novo. */
export function RequestErrorAlert({ error, onRetry, retrying, className }: RequestErrorAlertProps) {
  if (!error) return null
  const connection = isConnectionError(error)

  return (
    <Alert variant="destructive" className={className}>
      {connection ? <WifiOff /> : <CircleAlert />}
      <AlertTitle>{connection ? 'Falha de conexão' : 'Não foi possível concluir'}</AlertTitle>
      <AlertDescription>
        <p>{error.message}</p>
        {connection && onRetry && (
          <Button variant="outline" size="sm" className="mt-2" onClick={onRetry} disabled={retrying}>
            <RotateCw className={retrying ? 'animate-spin' : undefined} />
            Tentar novamente
          </Button>
        )}
      </AlertDescription>
    </Alert>
  )
}
