import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { RouterProvider } from 'react-router'
import { Toaster } from 'sonner'
import '@fontsource-variable/inter'
import '@/styles/globals.css'
import { AuthProvider } from '@/hooks/auth/auth-provider'
import { router } from '@/routes'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <AuthProvider>
      <RouterProvider router={router} />
      <Toaster position="top-center" theme="system" />
    </AuthProvider>
  </StrictMode>,
)
