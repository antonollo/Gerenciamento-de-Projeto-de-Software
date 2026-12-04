/**
 * Acesso seguro ao Web Storage: navegadores em modo privado ou com
 * armazenamento bloqueado lançam exceções, que aqui viram no-ops.
 */
type StorageKind = 'local' | 'session'

function getStorage(kind: StorageKind): Storage | null {
  try {
    return kind === 'local' ? window.localStorage : window.sessionStorage
  } catch {
    return null
  }
}

export function readItem(key: string, kind: StorageKind = 'local'): string | null {
  try {
    return getStorage(kind)?.getItem(key) ?? null
  } catch {
    return null
  }
}

export function writeItem(key: string, value: string, kind: StorageKind = 'local'): void {
  try {
    getStorage(kind)?.setItem(key, value)
  } catch {
    /* armazenamento indisponível */
  }
}

export function removeItem(key: string, kind: StorageKind = 'local'): void {
  try {
    getStorage(kind)?.removeItem(key)
  } catch {
    /* armazenamento indisponível */
  }
}
