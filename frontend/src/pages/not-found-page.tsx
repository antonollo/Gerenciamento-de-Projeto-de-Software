import { Link } from 'react-router'
import { Brand } from '@/components/common/brand'
import { Button } from '@/components/ui/button'
import { paths } from '@/routes/paths'

export function NotFoundPage() {
  return (
    <div className="flex flex-1 flex-col">
      <header className="mx-auto flex h-16 w-full max-w-6xl items-center px-4 sm:px-6">
        <Brand />
      </header>
      <main className="flex flex-1 flex-col items-center justify-center gap-4 px-4 pb-24 text-center">
        <p className="font-mono text-sm font-semibold text-primary">404</p>
        <h1 className="text-2xl font-bold tracking-tight">Página não encontrada</h1>
        <p className="max-w-sm text-muted-foreground">O endereço pode estar errado ou a página não existe mais.</p>
        <Button asChild>
          <Link to={paths.root}>Ir para o início</Link>
        </Button>
      </main>
    </div>
  )
}
