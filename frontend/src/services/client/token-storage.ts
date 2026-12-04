import { readItem, removeItem, writeItem } from '@/lib/storage'

const TOKEN_KEY = 'engajamento.access_token'

export const tokenStorage = {
  get: () => readItem(TOKEN_KEY),
  set: (token: string) => writeItem(TOKEN_KEY, token),
  clear: () => removeItem(TOKEN_KEY),
}
