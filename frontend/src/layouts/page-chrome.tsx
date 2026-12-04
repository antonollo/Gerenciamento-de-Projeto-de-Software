import { createContext, useContext, useEffect, useRef, useState, type ReactNode } from 'react'

export interface Crumb {
  label: string
  /** Sem `to` = página atual (último item). */
  to?: string
}

export interface HeaderTab<T extends string = string> {
  value: T
  label: string
  count?: number
}

export interface HeaderTabs<T extends string = string> {
  value: T
  options: HeaderTab<T>[]
  onChange: (value: T) => void
}

interface PageChrome {
  crumbs: Crumb[]
  tabs: HeaderTabs | null
}

interface PageChromeContextValue extends PageChrome {
  setChrome: (chrome: PageChrome) => void
}

const PageChromeContext = createContext<PageChromeContextValue | null>(null)

export function PageChromeProvider({ children }: { children: ReactNode }) {
  const [chrome, setChrome] = useState<PageChrome>({ crumbs: [], tabs: null })
  return <PageChromeContext.Provider value={{ ...chrome, setChrome }}>{children}</PageChromeContext.Provider>
}

export function usePageChromeState() {
  const context = useContext(PageChromeContext)
  if (!context) throw new Error('usePageChromeState deve ser usado dentro de <PageChromeProvider>.')
  return context
}

/**
 * Define a trilha de navegação e as abas do cabeçalho para a página atual
 * (no formato do cabeçalho de repositório do GitHub).
 */
export function usePageChrome<T extends string>(crumbs: Crumb[], tabs?: HeaderTabs<T> | null) {
  const { setChrome } = usePageChromeState()
  const onChangeRef = useRef(tabs?.onChange)
  onChangeRef.current = tabs?.onChange

  const key = JSON.stringify({ crumbs, value: tabs?.value, options: tabs?.options })

  useEffect(() => {
    const parsed = JSON.parse(key) as { crumbs: Crumb[]; value?: string; options?: HeaderTab[] }
    setChrome({
      crumbs: parsed.crumbs,
      tabs:
        parsed.options && parsed.value !== undefined
          ? {
              value: parsed.value,
              options: parsed.options,
              onChange: (value: string) => onChangeRef.current?.(value as T),
            }
          : null,
    })
  }, [key, setChrome])

  useEffect(() => () => setChrome({ crumbs: [], tabs: null }), [setChrome])
}
