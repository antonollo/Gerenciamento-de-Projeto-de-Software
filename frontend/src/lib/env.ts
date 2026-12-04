function readNumber(value: string | undefined, fallback: number): number {
  const parsed = Number(value)
  return Number.isFinite(parsed) && parsed > 0 ? parsed : fallback
}

export const env = {
  apiUrl: import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:8000/api/v1',
  apiTimeoutMs: readNumber(import.meta.env.VITE_API_TIMEOUT_MS, 10_000),
  pollingIntervalMs: readNumber(import.meta.env.VITE_POLLING_INTERVAL_MS, 8_000),
} as const
