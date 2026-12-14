'use client'

import { useState } from 'react'
import { ArrowRight, LockKeyhole, X } from 'lucide-react'

export type AuthUser = { id?: string; name?: string; email: string }
type AuthDialogProps = {
  mode: 'login' | 'register'
  onClose: () => void
  onModeChange: (mode: 'login' | 'register') => void
  onAuthenticated: (token: string, user: AuthUser) => void
  authenticate: (mode: 'login' | 'register', input: { email: string; password: string; name?: string }) => Promise<{ access_token: string; user: AuthUser }>
}

export default function AuthDialog({ mode, onClose, onModeChange, onAuthenticated, authenticate }: AuthDialogProps) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [name, setName] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const result = await authenticate(mode, { email: email.trim(), password, ...(mode === 'register' ? { name: name.trim() } : {}) })
      onAuthenticated(result.access_token, result.user)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : 'Could not connect. Check your API configuration and try again.')
    } finally {
      setBusy(false)
    }
  }

  return <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
    <section className="auth-modal" role="dialog" aria-modal="true" aria-labelledby="auth-heading">
      <button className="modal-close" onClick={onClose} aria-label="Close sign in dialog"><X size={18} /></button>
      <span className="hero-icon"><LockKeyhole size={18} /></span>
      <h2 id="auth-heading">{mode === 'login' ? 'Welcome back, scout.' : 'Create your scout account.'}</h2>
      <p>Your shortlist and scouting profiles sync to your secure backend account.</p>
      <form onSubmit={(event) => void submit(event)} className="auth-form">
        {mode === 'register' && <label>Your name<input required autoComplete="name" minLength={2} maxLength={80} value={name} onChange={(event) => setName(event.target.value)} /></label>}
        <label>Email address<input required type="email" autoComplete="email" maxLength={254} value={email} onChange={(event) => setEmail(event.target.value)} /></label>
        <label>Password<input required type="password" autoComplete={mode === 'login' ? 'current-password' : 'new-password'} minLength={8} maxLength={128} value={password} onChange={(event) => setPassword(event.target.value)} /></label>
        {error && <p className="auth-error" role="alert">{error}</p>}
        <button className="primary-button full-button" disabled={busy} type="submit">{busy ? 'Connecting securely…' : mode === 'login' ? 'Sign in' : 'Create account'} <ArrowRight size={15} /></button>
      </form>
      <button className="auth-switch" onClick={() => { setError(''); onModeChange(mode === 'login' ? 'register' : 'login') }}>{mode === 'login' ? 'New to Bananas? Create an account' : 'Already have an account? Sign in'}</button>
      <div className="auth-note"><LockKeyhole size={13} /> Credentials are sent only to your configured FastAPI backend.</div>
    </section>
  </div>
}
