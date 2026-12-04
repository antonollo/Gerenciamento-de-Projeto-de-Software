import { Link, Outlet } from 'react-router'
import { BrandMark } from '@/components/common/brand'
import { paths } from '@/routes/paths'

/** Entrada no formato da tela de login do GitHub: logo, caixa do formulário e caixa de alternativa. */
export function AuthLayout() {
  return (
    <div className="flex flex-1 flex-col items-center bg-background px-4 pt-10 pb-12 sm:pt-16">
      <Link
        to={paths.root}
        aria-label="Dúvidas em Aula — início"
        className="rounded-lg outline-none focus-visible:outline-2 focus-visible:outline-ring"
      >
        <BrandMark className="size-12" />
      </Link>
      <main className="mt-6 w-full max-w-[21.25rem]">
        <Outlet />
      </main>
      <footer className="mt-auto pt-16 text-center text-xs text-muted-foreground">Dúvidas em Aula · UTFPR</footer>
    </div>
  )
}
