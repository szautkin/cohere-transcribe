import { useEffect, useRef, useState } from 'react'
import { ApiKeyField } from './components/ApiKeyField'
import { FileDrop } from './components/FileDrop'
import { TranscriptPanel } from './components/TranscriptPanel'
import { transcribe, type TranscribeResponse } from './api'

const KEY_STORAGE = 'cohere_api_key'

const LANGUAGES: ReadonlyArray<readonly [string, string]> = [
  ['English', 'en'],
  ['French', 'fr'],
  ['German', 'de'],
  ['Italian', 'it'],
  ['Spanish', 'es'],
  ['Portuguese', 'pt'],
  ['Greek', 'el'],
  ['Dutch', 'nl'],
  ['Polish', 'pl'],
  ['Chinese (Mandarin)', 'zh'],
  ['Japanese', 'ja'],
  ['Korean', 'ko'],
  ['Vietnamese', 'vi'],
  ['Arabic', 'ar'],
]

interface ResultState extends TranscribeResponse {
  baseName: string
}

function stripExt(name: string): string {
  return name.replace(/\.[^./\\]+$/, '') || 'transcript'
}

export default function App() {
  const [apiKey, setApiKey] = useState<string>(() => localStorage.getItem(KEY_STORAGE) || '')
  const [remember, setRemember] = useState<boolean>(() => !!localStorage.getItem(KEY_STORAGE))
  const [file, setFile] = useState<File | null>(null)
  const [language, setLanguage] = useState<string>('en')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<ResultState | null>(null)
  const abortRef = useRef<AbortController | null>(null)

  useEffect(() => {
    if (remember && apiKey) localStorage.setItem(KEY_STORAGE, apiKey)
    else localStorage.removeItem(KEY_STORAGE)
  }, [apiKey, remember])

  const onTranscribe = async () => {
    if (!apiKey.trim()) return setError('Enter your Cohere API key.')
    if (!file) return setError('Choose an audio file.')
    setError(null)
    setResult(null)
    setBusy(true)
    abortRef.current?.abort()
    abortRef.current = new AbortController()
    try {
      const r = await transcribe(file, language, apiKey.trim(), abortRef.current.signal)
      setResult({ ...r, baseName: stripExt(file.name) })
    } catch (e) {
      if (e instanceof Error && e.name !== 'AbortError') setError(e.message)
      else if (!(e instanceof Error)) setError('Transcription failed.')
    } finally {
      setBusy(false)
    }
  }

  const onCancel = () => {
    abortRef.current?.abort()
    setBusy(false)
  }

  const canSubmit = !busy && !!file && !!apiKey.trim()

  return (
    <div className="app">
      <header className="app-header">
        <h1>Cohere Transcribe</h1>
        <p className="muted">Bring-your-own-key audio transcription</p>
      </header>

      <main>
        <ApiKeyField
          value={apiKey}
          onChange={setApiKey}
          remember={remember}
          onRememberChange={setRemember}
        />

        <section className="card">
          <FileDrop file={file} onChange={setFile} disabled={busy} />

          <label>
            <span className="label">Language</span>
            <select
              value={language}
              onChange={(e) => setLanguage(e.target.value)}
              disabled={busy}
            >
              {LANGUAGES.map(([label, code]) => (
                <option key={code} value={code}>
                  {label}
                </option>
              ))}
            </select>
          </label>

          <div className="row gap">
            <button className="primary" onClick={onTranscribe} disabled={!canSubmit}>
              {busy ? 'Transcribing…' : 'Transcribe'}
            </button>
            {busy && (
              <button className="ghost" onClick={onCancel}>
                Cancel
              </button>
            )}
          </div>
          {error && <p className="error">{error}</p>}
          {busy && (
            <p className="muted small">
              Long audio is split into 10-minute chunks. ~10–20s per chunk over the network.
            </p>
          )}
        </section>

        {result && (
          <TranscriptPanel
            text={result.text}
            durationS={result.duration_s}
            chunks={result.chunks}
            baseName={result.baseName}
          />
        )}
      </main>

      <footer>
        <p>
          Powered by{' '}
          <a href="https://cohere.com" target="_blank" rel="noreferrer">
            Cohere
          </a>{' '}
          ·{' '}
          <a
            href="https://docs.cohere.com/reference/create-audio-transcription"
            target="_blank"
            rel="noreferrer"
          >
            Transcribe API
          </a>{' '}
          ·{' '}
          <a
            href="https://huggingface.co/CohereLabs/cohere-transcribe-03-2026"
            target="_blank"
            rel="noreferrer"
          >
            Model card
          </a>
        </p>
      </footer>
    </div>
  )
}
