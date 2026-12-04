import { describe, expect, it } from 'vitest'
import { formatRelativeTime, isCompleteJoinCode, normalizeJoinCode, parseApiDate } from '@/lib/formatters'

describe('normalizeJoinCode', () => {
  it('remove espaços e traços e coloca em maiúsculas', () => {
    expect(normalizeJoinCode(' ab-c 12 3 ')).toBe('ABC123')
  })

  it('limita a 6 caracteres', () => {
    expect(normalizeJoinCode('abcdefgh')).toBe('ABCDEF')
    expect(isCompleteJoinCode('abc12')).toBe(false)
    expect(isCompleteJoinCode('abc123')).toBe(true)
  })
})

describe('parseApiDate', () => {
  it('trata datas sem fuso como UTC', () => {
    expect(parseApiDate('2026-12-04T10:00:00').toISOString()).toBe('2026-12-04T10:00:00.000Z')
  })

  it('respeita o fuso quando informado', () => {
    expect(parseApiDate('2026-12-04T10:00:00-03:00').toISOString()).toBe('2026-12-04T13:00:00.000Z')
  })
})

describe('formatRelativeTime', () => {
  const now = new Date('2026-12-04T12:00:00Z')

  it('mostra "agora" para menos de um minuto', () => {
    expect(formatRelativeTime('2026-12-04T11:59:40Z', now)).toBe('agora')
  })

  it('mostra minutos e horas no passado', () => {
    expect(formatRelativeTime('2026-12-04T11:55:00Z', now)).toBe('há 5 minutos')
    expect(formatRelativeTime('2026-12-04T10:00:00Z', now)).toBe('há 2 horas')
  })
})
