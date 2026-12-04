import { createBrowserRouter, type RouteObject } from 'react-router'
import { FullPageLoader } from '@/components/common/full-page-status'
import { AppLayout } from '@/layouts/app-layout'
import { AuthLayout } from '@/layouts/auth-layout'
import { NotFoundPage } from '@/pages/not-found-page'
import { GuestOnly, HomeRedirect, RequireAuth } from './guards'
import { paths } from './paths'

// Cada tela é carregada sob demanda, para o primeiro acesso ser leve em redes lentas.
export const routes: RouteObject[] = [
  { path: paths.root, element: <HomeRedirect /> },
  {
    element: (
      <GuestOnly>
        <AuthLayout />
      </GuestOnly>
    ),
    hydrateFallbackElement: <FullPageLoader />,
    children: [
      {
        path: paths.login,
        lazy: async () => ({ Component: (await import('@/pages/auth/login-page')).LoginPage }),
      },
      {
        path: paths.register,
        lazy: async () => ({ Component: (await import('@/pages/auth/register-page')).RegisterPage }),
      },
    ],
  },
  {
    element: (
      <RequireAuth role="student">
        <AppLayout />
      </RequireAuth>
    ),
    children: [
      {
        path: paths.studentHome,
        lazy: async () => ({ Component: (await import('@/pages/student/student-home-page')).StudentHomePage }),
      },
      {
        path: paths.studentSession(':joinCode'),
        lazy: async () => ({
          Component: (await import('@/pages/student/student-session-page')).StudentSessionPage,
        }),
      },
    ],
  },
  {
    element: (
      <RequireAuth role="professor">
        <AppLayout />
      </RequireAuth>
    ),
    children: [
      {
        path: paths.professorHome,
        lazy: async () => ({
          Component: (await import('@/pages/professor/professor-home-page')).ProfessorHomePage,
        }),
      },
      {
        path: paths.professorSession(':sessionId'),
        lazy: async () => ({
          Component: (await import('@/pages/professor/professor-session-page')).ProfessorSessionPage,
        }),
      },
    ],
  },
  { path: '*', element: <NotFoundPage /> },
]

export const router = createBrowserRouter(routes)
