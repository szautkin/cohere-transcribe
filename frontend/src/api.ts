export interface TranscribeResponse {
  text: string
  duration_s: number
  chunks: number
  language: string
}

async function readError(res: Response): Promise<string> {
  const ct = res.headers.get('content-type') || ''
  if (ct.includes('application/json')) {
    try {
      const body = await res.json()
      if (typeof body?.detail === 'string') return body.detail
      if (typeof body?.message === 'string') return body.message
      return JSON.stringify(body)
    } catch {
      /* fall through */
    }
  }
  try {
    return (await res.text()) || res.statusText
  } catch {
    return res.statusText || `HTTP ${res.status}`
  }
}

export async function transcribe(
  file: File,
  language: string,
  apiKey: string,
  signal?: AbortSignal,
): Promise<TranscribeResponse> {
  const fd = new FormData()
  fd.append('file', file)
  fd.append('language', language)
  const res = await fetch('/api/transcribe', {
    method: 'POST',
    headers: { Authorization: `Bearer ${apiKey}` },
    body: fd,
    signal,
  })
  if (!res.ok) throw new Error(await readError(res))
  return res.json()
}

export async function exportFile(
  format: 'txt' | 'docx',
  text: string,
  filename: string,
): Promise<Blob> {
  const res = await fetch(`/api/export/${format}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text, filename }),
  })
  if (!res.ok) throw new Error(await readError(res))
  return res.blob()
}

export function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 100)
}
