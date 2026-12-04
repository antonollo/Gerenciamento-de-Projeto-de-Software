import { useEffect, useRef } from 'react'
import { X } from 'lucide-react'
import { BrandMark } from '@/components/common/brand'
import { Button } from '@/components/ui/button'
import { useQrCode } from '@/hooks/use-qr-code'
import { paths } from '@/routes/paths'

interface ProjectorViewProps {
  title: string
  joinCode: string
  onClose: () => void
}

/**
 * Código em tela cheia para projetar em sala, com QR code para entrar direto
 * (como Slido e Mentimeter). Fecha com Esc ou pelo botão.
 */
export function ProjectorView({ title, joinCode, onClose }: ProjectorViewProps) {
  const closeRef = useRef<HTMLButtonElement>(null)
  const host = window.location.host
  const qr = useQrCode(`${window.location.origin}${paths.studentSession(joinCode)}`)

  useEffect(() => {
    closeRef.current?.focus()
    const previousOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'

    const handleKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') onClose()
    }
    window.addEventListener('keydown', handleKey)

    document.documentElement.requestFullscreen?.().catch(() => undefined)

    return () => {
      window.removeEventListener('keydown', handleKey)
      document.body.style.overflow = previousOverflow
      if (document.fullscreenElement) void document.exitFullscreen().catch(() => undefined)
    }
  }, [onClose])

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label={`Código da sessão ${joinCode}`}
      className="fixed inset-0 z-50 flex flex-col bg-background"
    >
      <div className="flex items-center justify-between gap-4 border-b px-6 py-4">
        <div className="flex min-w-0 items-center gap-3">
          <BrandMark className="size-8 shrink-0" />
          <p className="truncate text-lg font-semibold">{title}</p>
        </div>
        <Button ref={closeRef} variant="outline" onClick={onClose}>
          <X aria-hidden="true" />
          Fechar
        </Button>
      </div>

      <div className="flex flex-1 flex-col items-center justify-center gap-10 px-6 py-8 lg:flex-row lg:gap-20">
        <div className="grid justify-items-center gap-4 text-center lg:justify-items-start lg:text-left">
          <p className="text-3xl text-muted-foreground">
            Acesse <span className="font-semibold text-foreground">{host}</span>
          </p>
          <p className="text-3xl text-muted-foreground">e digite o código</p>
          <p className="font-mono text-[min(18vw,11rem)] leading-none font-bold tracking-[0.06em]">{joinCode}</p>
          <p className="text-2xl text-muted-foreground">Ninguém vê quem enviou a dúvida.</p>
        </div>
        {qr && (
          <figure className="grid justify-items-center gap-3">
            <img
              src={qr}
              alt={`QR code para entrar na sessão ${joinCode}`}
              className="size-56 rounded-md border bg-white p-2 lg:size-72"
            />
            <figcaption className="text-xl text-muted-foreground">ou aponte a câmera</figcaption>
          </figure>
        )}
      </div>
    </div>
  )
}
