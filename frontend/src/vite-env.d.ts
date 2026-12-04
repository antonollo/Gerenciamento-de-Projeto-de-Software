/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_URL?: string
  readonly VITE_API_TIMEOUT_MS?: string
  readonly VITE_POLLING_INTERVAL_MS?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
