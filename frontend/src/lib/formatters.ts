const JOIN_CODE_LENGTH = 6

/** Normaliza o código curto da sessão: remove espaços/traços e coloca em maiúsculas. */
export function normalizeJoinCode(value: string): string {
  return value
    .replace(/[^a-z0-9]/gi, '')
    .toUpperCase()
    .slice(0, JOIN_CODE_LENGTH)
}

export function isCompleteJoinCode(value: string): boolean {
  return normalizeJoinCode(value).length === JOIN_CODE_LENGTH
}

/**
 * Converte datas da API em `Date`. O backend envia datas UTC sem fuso
 * (ex.: "2026-12-04T07:57:00"); sem o "Z" o navegador as trataria como hora local.
 */
export function parseApiDate(value: string | Date): Date {
  if (value instanceof Date) return value
  const hasTimezone = /([zZ]|[+-]\d{2}:?\d{2})$/.test(value)
  return new Date(hasTimezone ? value : `${value}Z`)
}

const relativeFormatter = new Intl.RelativeTimeFormat('pt-BR', { numeric: 'auto' })

const UNITS: Array<[Intl.RelativeTimeFormatUnit, number]> = [
  ['day', 86_400],
  ['hour', 3_600],
  ['minute', 60],
]

/** Converte uma data em texto relativo curto (ex.: "há 5 minutos"). */
export function formatRelativeTime(date: string | Date, now: Date = new Date()): string {
  const value = parseApiDate(date)
  const diffSeconds = Math.round((value.getTime() - now.getTime()) / 1000)

  if (Math.abs(diffSeconds) < 45) return 'agora'

  for (const [unit, secondsInUnit] of UNITS) {
    if (Math.abs(diffSeconds) >= secondsInUnit || unit === 'minute') {
      return relativeFormatter.format(Math.round(diffSeconds / secondsInUnit), unit)
    }
  }

  return relativeFormatter.format(diffSeconds, 'second')
}

const dateTimeFormatter = new Intl.DateTimeFormat('pt-BR', {
  day: '2-digit',
  month: 'short',
  hour: '2-digit',
  minute: '2-digit',
})

export function formatDateTime(date: string | Date): string {
  return dateTimeFormatter.format(parseApiDate(date))
}

export function pluralize(count: number, singular: string, plural: string): string {
  return `${count} ${count === 1 ? singular : plural}`
}
