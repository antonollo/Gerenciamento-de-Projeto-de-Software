import type { UserRole } from '@/types/auth'

export const paths = {
  root: '/',
  login: '/entrar',
  register: '/cadastro',
  studentHome: '/aluno',
  studentSession: (joinCode: string) => `/aluno/sessao/${joinCode}`,
  professorHome: '/professor',
  professorSession: (sessionId: number | string) => `/professor/sessoes/${sessionId}`,
} as const

export function homePathFor(role: UserRole): string {
  return role === 'professor' ? paths.professorHome : paths.studentHome
}
