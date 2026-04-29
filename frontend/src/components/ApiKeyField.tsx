import { useState } from 'react'

interface Props {
  value: string
  onChange: (value: string) => void
  remember: boolean
  onRememberChange: (remember: boolean) => void
}

export function ApiKeyField({ value, onChange, remember, onRememberChange }: Props) {
  const [revealed, setRevealed] = useState(false)
  return (
    <section className="card">
      <label>
        <span className="label">Cohere API key</span>
        <div className="input-row">
          <input
            type={revealed ? 'text' : 'password'}
            autoComplete="off"
            spellCheck={false}
            placeholder="Paste your key…"
            value={value}
            onChange={(e) => onChange(e.target.value)}
          />
          <button
            type="button"
            className="ghost"
            onClick={() => setRevealed((r) => !r)}
            aria-label={revealed ? 'Hide key' : 'Show key'}
          >
            {revealed ? 'Hide' : 'Show'}
          </button>
        </div>
      </label>
      <label className="checkbox">
        <input
          type="checkbox"
          checked={remember}
          onChange={(e) => onRememberChange(e.target.checked)}
        />
        <span>Remember in this browser (localStorage)</span>
      </label>
      <p className="muted small">
        Get a key at{' '}
        <a href="https://dashboard.cohere.com/api-keys" target="_blank" rel="noreferrer">
          dashboard.cohere.com
        </a>
        . Sent to this app's backend on each request and forwarded to Cohere — never stored
        server-side.
      </p>
    </section>
  )
}
