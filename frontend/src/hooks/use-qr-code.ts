import { useEffect, useState } from 'react'
import QRCode from 'qrcode'

/** Gera (no navegador) a imagem de um QR code para o texto informado. */
export function useQrCode(text: string, size = 480): string | null {
  const [dataUrl, setDataUrl] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false
    QRCode.toDataURL(text, { margin: 1, width: size, errorCorrectionLevel: 'M' })
      .then((url) => {
        if (!cancelled) setDataUrl(url)
      })
      .catch(() => undefined)
    return () => {
      cancelled = true
    }
  }, [text, size])

  return dataUrl
}
