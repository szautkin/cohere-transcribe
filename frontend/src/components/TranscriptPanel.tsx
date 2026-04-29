import { useState } from 'react'
import { downloadBlob, exportFile } from '../api'

interface Props {
  text: string
  durationS: number
  chunks: number
  baseName: string
}

export function TranscriptPanel({ text, durationS, chunks, baseName }: Props) {
  const [copied, setCopied] = useState(false)
  const [exporting, setExporting] = useState<'txt' | 'docx' | null>(null)
  const [error, setError] = useState<string | null>(null)

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      setError('Could not copy to clipboard.')
    }
  }

  const download = async (format: 'txt' | 'docx') => {
    setError(null)
    setExporting(format)
    try {
      const blob = await exportFile(format, text, baseName)
      downloadBlob(blob, `${baseName}.${format}`)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Export failed.')
    } finally {
      setExporting(null)
    }
  }

  return (
    <section className="card">
      <div className="row between">
        <h2>Transcript</h2>
        <div className="row gap">
          <button onClick={copy} className="ghost">
            {copied ? 'Copied!' : 'Copy'}
          </button>
          <button onClick={() => download('txt')} disabled={exporting !== null}>
            {exporting === 'txt' ? '…' : '.txt'}
          </button>
          <button onClick={() => download('docx')} disabled={exporting !== null}>
            {exporting === 'docx' ? '…' : '.docx'}
          </button>
        </div>
      </div>
      <textarea readOnly value={text} rows={18} />
      <div className="muted small">
        {durationS.toFixed(1)}s audio · {chunks} chunk{chunks === 1 ? '' : 's'} ·{' '}
        {text.length.toLocaleString()} chars
      </div>
      {error && <p className="error small">{error}</p>}
    </section>
  )
}
