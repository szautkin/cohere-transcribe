import { useRef, useState } from 'react'

interface Props {
  file: File | null
  onChange: (file: File | null) => void
  disabled?: boolean
}

const ACCEPTED = '.m4a,.mp3,.wav,.flac,.ogg,.mpga,.mpeg,audio/*'

export function FileDrop({ file, onChange, disabled }: Props) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [dragOver, setDragOver] = useState(false)

  const handleFiles = (files: FileList | null) => {
    if (!files || files.length === 0) return
    onChange(files[0])
  }

  return (
    <div
      className={`dropzone${dragOver ? ' over' : ''}${disabled ? ' disabled' : ''}`}
      onClick={() => !disabled && inputRef.current?.click()}
      onDragOver={(e) => {
        e.preventDefault()
        if (!disabled) setDragOver(true)
      }}
      onDragLeave={() => setDragOver(false)}
      onDrop={(e) => {
        e.preventDefault()
        setDragOver(false)
        if (!disabled) handleFiles(e.dataTransfer.files)
      }}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if ((e.key === 'Enter' || e.key === ' ') && !disabled) inputRef.current?.click()
      }}
    >
      <input
        ref={inputRef}
        type="file"
        accept={ACCEPTED}
        hidden
        onChange={(e) => handleFiles(e.target.files)}
        disabled={disabled}
      />
      {file ? (
        <div>
          <strong>{file.name}</strong>
          <div className="muted small">{(file.size / 1e6).toFixed(1)} MB · click to replace</div>
        </div>
      ) : (
        <div>
          <strong>Drop an audio file here</strong>
          <div className="muted small">or click to choose · m4a, mp3, wav, flac, ogg</div>
        </div>
      )}
    </div>
  )
}
