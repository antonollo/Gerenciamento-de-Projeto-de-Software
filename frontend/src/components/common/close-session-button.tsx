import { useEffect, useState } from 'react'
import { Loader2, Power } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'

interface CloseSessionButtonProps {
  onConfirm: () => Promise<void> | void
  pending?: boolean
  size?: 'sm' | 'default'
  className?: string
}

/** Encerrar exige dois cliques: o primeiro pede confirmação no próprio botão. */
export function CloseSessionButton({ onConfirm, pending, size = 'sm', className }: CloseSessionButtonProps) {
  const [confirming, setConfirming] = useState(false)

  useEffect(() => {
    if (!confirming) return
    const timer = window.setTimeout(() => setConfirming(false), 4000)
    return () => window.clearTimeout(timer)
  }, [confirming])

  if (pending) {
    return (
      <Button variant="outline" size={size} disabled className={className}>
        <Loader2 className="animate-spin" aria-hidden="true" />
        Encerrando…
      </Button>
    )
  }

  return (
    <Button
      variant="destructive"
      size={size}
      className={cn(confirming && 'border-destructive bg-destructive text-white hover:bg-destructive/90', className)}
      onClick={() => {
        if (confirming) {
          setConfirming(false)
          void onConfirm()
        } else {
          setConfirming(true)
        }
      }}
    >
      <Power aria-hidden="true" />
      {confirming ? 'Confirmar encerramento' : 'Encerrar sessão'}
    </Button>
  )
}
