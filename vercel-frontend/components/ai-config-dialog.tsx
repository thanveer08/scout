'use client'

import { useState } from 'react'
import { ArrowUpRight, KeyRound, Sparkles, X } from 'lucide-react'

export default function AiConfigDialog({ online, onClose, configure }: { online: boolean; onClose: () => void; configure: (apiKey: string) => Promise<void> }) {
  const [apiKey, setApiKey] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try { await configure(apiKey.trim()); setApiKey(''); onClose() } catch { setError('Could not configure Gemini. Check the FastAPI service and try again.') } finally { setBusy(false) }
  }
  return <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
    <section className="ai-modal" role="dialog" aria-modal="true" aria-labelledby="ai-config-title">
      <button className="modal-close" onClick={onClose} aria-label="Close AI configuration"><X size={18} /></button>
      <span className="hero-icon"><Sparkles size={18} /></span>
      <h2 id="ai-config-title">Connect your scouting AI</h2>
      <p>Configure Gemini through your FastAPI backend. The key is sent over HTTPS in the request body and is not stored in this browser.</p>
      <div className="ai-status-line"><span>AI STATUS</span><span className="backend-status"><i className={online ? 'online' : ''} />{online ? 'Gemini connected' : 'Not configured'}</span></div>
      <form className="ai-config-form" onSubmit={(event) => void submit(event)}>
        <label htmlFor="gemini-api-key"><KeyRound size={14} /> Google Gemini API key</label>
        <input id="gemini-api-key" type="password" autoComplete="off" required minLength={12} maxLength={512} value={apiKey} onChange={(event) => setApiKey(event.target.value)} placeholder="Paste Gemini API key" />
        {error && <p className="auth-error" role="alert">{error}</p>}
        <button className="primary-button full-button" type="submit" disabled={busy}>{busy ? 'Configuring securely…' : 'Save to scouting backend'} <ArrowUpRight size={15} /></button>
      </form>
      <p className="ai-help">The backend must accept <code>POST /scouting/ai-config</code> and store secrets securely. Never return this key in API responses or logs.</p>
    </section>
  </div>
}
