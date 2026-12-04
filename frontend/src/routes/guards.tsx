import type { ReactNode } from 'react'
import { Navigate, useLocation } from 'react-router'
import { FullPageLoader, FullPageOffline } from '@/components/common/full-page-status'
import { useAuth } from '@/hooks/auth/use-auth'
import type { UserRole } from '@/types/auth'
import { homePathFor, paths } from './paths'

export interface LocationState {
  from?: string
}

/** Bloqueia a rota para quem não está autenticado ou não tem o papel exigido. */
export function RequireAuth({ role, children }: { role: UserRole; children: ReactNode }) {
  const { status, user, restoreError, retryRestore, logout } = useAuth()
  const location = useLocation()

  if (status === 'restoring') return <FullPageLoader label="Restaurando sua sessão…" />

  if (status === 'offline') {
    return (
      <FullPageOffline
        message={restoreError?.message ?? 'Verifique sua conexão.'}
        onRetry={retryRestore}
        onLogout={logout}
      />
    )
  }

  if (status === 'anonymous' || !user) {
    const state: LocationState = { from: location.pathname + location.search }
    return <Navigate to={paths.login} replace state={state} />
  }

  if (user.role !== role) {
    return <Navigate to={homePathFor(user.role)} replace />
  }

  return children
}

/** Telas de login/cadastro: quem já está autenticado vai direto para sua página inicial. */
export function GuestOnly({ children }: { children: ReactNode }) {
  const { status, user } = useAuth()

  if (status === 'restoring') return <FullPageLoader />
  if (status === 'authenticated' && user) return <Navigate to={homePathFor(user.role)} replace />

  return children
}

export function HomeRedirect() {
  const { status, user, restoreError, retryRestore, logout } = useAuth()

  if (status === 'restoring') return <FullPageLoader label="Restaurando sua sessão…" />
  if (status === 'offline') {
    return (
      <FullPageOffline
        message={restoreError?.message ?? 'Verifique sua conexão.'}
        onRetry={retryRestore}
        onLogout={logout}
      />
    )
  }
  if (status === 'authenticated' && user) return <Navigate to={homePathFor(user.role)} replace />

  return <Navigate to={paths.login} replace />
}
