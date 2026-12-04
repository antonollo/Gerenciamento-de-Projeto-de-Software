import { ChevronLeft } from 'lucide-react'
import { Link, Outlet, useNavigate } from 'react-router'
import { BrandMark } from '@/components/common/brand'
import { Counter } from '@/components/common/segmented-control'
import { UserMenu } from '@/components/common/user-menu'
import { useAuth } from '@/hooks/auth/use-auth'
import { cn } from '@/lib/utils'
import { homePathFor, paths } from '@/routes/paths'
import { PageChromeProvider, usePageChromeState } from './page-chrome'

function Header() {
  const { user, logout } = useAuth()
  const { crumbs, tabs } = usePageChromeState()
  const navigate = useNavigate()
  const home = user ? homePathFor(user.role) : paths.root
  const parent = crumbs.length > 1 ? crumbs[crumbs.length - 2] : null

  const handleLogout = () => {
    logout()
    navigate(paths.login, { replace: true })
  }

  return (
    <header className="border-b bg-background">
      <div className="mx-auto flex h-16 w-full max-w-[76rem] items-center gap-3 px-4 sm:px-6 lg:px-8">
        <Link to={home} aria-label="Dúvidas em Aula — início" className="shrink-0 rounded-lg">
          <BrandMark className="size-8" />
        </Link>

        {parent?.to && (
          <Link
            to={parent.to}
            aria-label={`Voltar para ${parent.label}`}
            className="-mr-1 flex size-9 shrink-0 items-center justify-center rounded-md text-muted-foreground hover:bg-accent sm:hidden"
          >
            <ChevronLeft className="size-5" aria-hidden="true" />
          </Link>
        )}

        <nav aria-label="Trilha de navegação" className="min-w-0 flex-1">
          <ol className="flex min-w-0 items-center gap-2 text-base">
            {crumbs.map((crumb, index) => {
              const last = index === crumbs.length - 1
              return (
                <li
                  key={`${crumb.label}-${index}`}
                  className={cn('flex min-w-0 items-center gap-2', !last && 'max-sm:hidden')}
                >
                  {crumb.to && !last ? (
                    <Link to={crumb.to} className="truncate rounded-md px-1.5 py-1 hover:bg-accent">
                      {crumb.label}
                    </Link>
                  ) : (
                    <h1 className="truncate px-1.5 font-semibold" aria-current="page">
                      {crumb.label}
                    </h1>
                  )}
                  {!last && (
                    <span className="text-lg text-muted-foreground/70" aria-hidden="true">
                      /
                    </span>
                  )}
                </li>
              )
            })}
          </ol>
        </nav>

        {user && <UserMenu user={user} onLogout={handleLogout} />}
      </div>

      {tabs && (
        <nav aria-label="Seções da página" className="mx-auto w-full max-w-[76rem] px-2 sm:px-4 lg:px-6">
          <div role="tablist" className="-mb-px flex gap-1 overflow-x-auto">
            {tabs.options.map((option) => {
              const selected = option.value === tabs.value
              return (
                <button
                  key={option.value}
                  type="button"
                  role="tab"
                  aria-selected={selected}
                  onClick={() => tabs.onChange(option.value)}
                  className={cn(
                    'relative flex h-12 shrink-0 cursor-pointer items-center px-1 text-sm whitespace-nowrap',
                    'after:absolute after:inset-x-1 after:bottom-0 after:h-0.5 after:rounded-full',
                    selected ? 'font-semibold text-foreground after:bg-primary' : 'text-muted-foreground',
                  )}
                >
                  <span className="flex items-center gap-2 rounded-md px-2 py-1.5 hover:bg-accent">
                    {option.label}
                    {option.count !== undefined && <Counter value={option.count} />}
                  </span>
                </button>
              )
            })}
          </div>
        </nav>
      )}
    </header>
  )
}

export function AppLayout() {
  return (
    <PageChromeProvider>
      <div className="flex flex-1 flex-col">
        <Header />
        <main className="mx-auto flex w-full max-w-[76rem] min-w-0 flex-1 flex-col px-4 py-6 sm:px-6 sm:py-8 lg:px-8 [&>*]:min-w-0">
          <Outlet />
        </main>
        <footer className="border-t">
          <div className="mx-auto flex w-full max-w-[76rem] flex-wrap items-center justify-between gap-2 px-4 py-6 text-xs text-muted-foreground sm:px-6 lg:px-8">
            <span>Dúvidas em Aula</span>
            <span>Projeto de Gerenciamento de Projeto de Software · UTFPR</span>
          </div>
        </footer>
      </div>
    </PageChromeProvider>
  )
}
