export interface ClassSession {
  id: number
  title: string
  join_code: string
  is_active: boolean
  professor_id: number
  created_at: string
  closed_at: string | null
}

export interface SessionJoin {
  id: number
  title: string
  join_code: string
  is_active: boolean
}

export interface CreateSessionRequest {
  title: string
}
