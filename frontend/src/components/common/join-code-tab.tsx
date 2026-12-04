import { CopyButton } from '@/components/common/copy-button'
import { useQrCode } from '@/hooks/use-qr-code'
import { paths } from '@/routes/paths'

interface JoinCodeTabProps {
  joinCode: string
  active: boolean
}

/** Aba "Código da aula": código grande, QR code e atalhos, como o "Código da turma" do Google Classroom. */
export function JoinCodeTab({ joinCode, active }: JoinCodeTabProps) {
  const host = window.location.host
  const link = `${window.location.origin}${paths.studentSession(joinCode)}`
  const qr = useQrCode(link, 320)

  return (
    <div className="overflow-hidden rounded-md border">
      <div className="grid gap-8 p-6 sm:p-8 md:grid-cols-[1fr_auto] md:items-center">
        <div className="grid gap-3">
          <p className="text-sm text-muted-foreground">
            {active ? (
              <>
                Os estudantes acessam <span className="font-semibold text-foreground">{host}</span> e digitam
              </>
            ) : (
              'Sessão encerrada. O código não aceita novas dúvidas.'
            )}
          </p>
          <p className="font-mono text-6xl font-bold tracking-[0.08em] sm:text-7xl">{joinCode}</p>
          <div className="mt-2 flex flex-wrap gap-2">
            <CopyButton value={joinCode} successMessage="Código copiado" size="default">
              Copiar código
            </CopyButton>
            <CopyButton value={link} successMessage="Link copiado" size="default">
              Copiar link
            </CopyButton>
          </div>
        </div>
        {qr && active && (
          <figure className="grid justify-items-center gap-2 max-md:hidden">
            <img
              src={qr}
              alt={`QR code para entrar na sessão ${joinCode}`}
              className="size-40 rounded-md border bg-white p-1.5"
            />
            <figcaption className="text-xs text-muted-foreground">Entrar pelo celular</figcaption>
          </figure>
        )}
      </div>
    </div>
  )
}
