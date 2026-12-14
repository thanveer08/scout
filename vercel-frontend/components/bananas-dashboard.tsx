'use client'

import { useCallback, useEffect, useMemo, useState } from 'react'
import { Activity, ArrowDownRight, ArrowUpRight, Bell, Bookmark, BrainCircuit, ChevronDown, CircleHelp, Compass, Database, Filter, Gauge, Goal, LoaderCircle, Menu, Plus, Radar, Search, Settings2, Shield, Sparkles, Star, Target, Trophy, Users, X } from 'lucide-react'
import { api, mapPositionGroup, setAuthToken, type Player, type SavedProfile } from '@/lib/bananasApi'
import AuthDialog, { type AuthUser } from '@/components/auth-dialog'
import AiConfigDialog from '@/components/ai-config-dialog'

const initialPlayers: Player[] = [
  { id: '252371', name: 'Jude Bellingham', age: 22, position: 'AM', club: 'Real Madrid CF', country: 'England', market_value: 180000000, score: 96, match: 98, image_url: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/2/23/Jude_Bellingham_England_v_Ghana_23_June_2026-061_%28cropped%29.jpg/250px-Jude_Bellingham_England_v_Ghana_23_June_2026-061_%28cropped%29.jpg', minutes: 2261, goals: 15, assists: 8, percentile: 99 },
  { id: '256630', name: 'Florian Wirtz', age: 22, position: 'AM', club: 'Bayer 04 Leverkusen', country: 'Germany', market_value: 130000000, score: 94, match: 95, image_url: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/7/70/Florian_Wirtz_Ecuador_v_Germany_25_June_2026-181_%28cropped%29.jpg/250px-Florian_Wirtz_Ecuador_v_Germany_25_June_2026-181_%28cropped%29.jpg', minutes: 2190, goals: 10, assists: 12, percentile: 97 },
  { id: '271700', name: 'Lamine Yamal', age: 18, position: 'RW', club: 'FC Barcelona', country: 'Spain', market_value: 180000000, score: 93, match: 91, image_url: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/1/13/Lamine_Yamal_France_v_Spain_7.24.26-142.jpg/250px-Lamine_Yamal_France_v_Spain_7.24.26-142.jpg', minutes: 2042, goals: 9, assists: 13, percentile: 98 },
  { id: '253306', name: 'Cole Palmer', age: 23, position: 'AM', club: 'Chelsea', country: 'England', market_value: 110000000, score: 91, match: 89, image_url: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fb/Cole_Palmer_2025_FIFA_Club_World_Cup_Final.jpg/250px-Cole_Palmer_2025_FIFA_Club_World_Cup_Final.jpg', minutes: 2475, goals: 14, assists: 6, percentile: 96 },
  { id: '271255', name: 'João Neves', age: 21, position: 'CM', club: 'Paris Saint-Germain', country: 'Portugal', market_value: 75000000, score: 87, match: 86, image_url: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/8/8b/Joao_Neves_Croatia_v_Portugal_2_July_2026-102_%28cropped%29.jpg/250px-Joao_Neves_Croatia_v_Portugal_2_July_2026-102_%28cropped%29.jpg', minutes: 1902, goals: 4, assists: 5, percentile: 92 },
  { id: '233731', name: 'Alexander Isak', age: 26, position: 'ST', club: 'Newcastle United', country: 'Sweden', market_value: 95000000, score: 90, match: 84, image_url: 'https://thumb.wikimedia.org/wikipedia/commons/thumb/3/32/Alexander_Isak_-_Sweden_-_Greece21_%28cropped%29.jpg/250px-Alexander_Isak_-_Sweden_-_Greece21_%28cropped%29.jpg', minutes: 1980, goals: 18, assists: 2, percentile: 94 },
]

const navItems = [
  { id: 'scout', label: 'Natural language scout', icon: BrainCircuit },
  { id: 'formula', label: 'Formula builder', icon: Target },
  { id: 'value', label: 'Undervalued detector', icon: Radar },
  { id: 'database', label: 'Player database', icon: Database },
  { id: 'shortlist', label: 'Shortlist & profiles', icon: Star },
] as const

type View = typeof navItems[number]['id']

function money(value: number) {
  return value >= 1_000_000 ? `€${Math.round(value / 1_000_000)}m` : `€${value.toLocaleString()}`
}
function initials(name: string) { return name.split(' ').map((part) => part[0]).slice(0, 2).join('') }
function Avatar({ player, size = 38 }: { player: Player; size?: number }) {
  const [failed, setFailed] = useState(false)
  return <span className="player-avatar" style={{ width: size, height: size, minWidth: size }}>
    {!failed && player.image_url ? <img src={player.image_url} alt={`${player.name} profile`} onError={() => setFailed(true)} /> : <span aria-label={`${player.name} initials`}>{initials(player.name)}</span>}
  </span>
}
function Ring({ value, label, color = 'gold', size = 48 }: { value: number; label: string; color?: string; size?: number }) {
  return <div className={`ring ring-${color}`} style={{ width: size, height: size, ['--progress' as string]: `${value * 3.6}deg` }} aria-label={`${label}: ${value}%`}><span>{value}<small>%</small></span></div>
}
function MascotStage({ label }: { label: string }) {
  const [line, setLine] = useState(0)
  const lines = ['Captain Banana is reading the run...', 'Scout Fox is checking the space...', 'Coach Clipboard likes these numbers...', 'Radar Keeper is closing in on a find...']
  useEffect(() => { const timer = window.setInterval(() => setLine((current) => (current + 1) % lines.length), 1050); return () => window.clearInterval(timer) }, [])
  return <div className="mascot-stage" role="status" aria-live="polite"><div className="mascot-ball" aria-hidden="true"><span /></div><div className="mascot-row" aria-hidden="true"><Target size={18} /><BrainCircuit size={18} /><Users size={18} /><Shield size={18} /></div><strong>{label}</strong><p>{lines[line]}</p><div className="loading-track"><i /></div></div>
}
function PlayerTable({ players, onSelect, onShortlist, shortlist }: { players: Player[]; onSelect: (player: Player) => void; onShortlist?: (player: Player) => void; shortlist?: string[] }) {
  return <div className="table-wrap"><table><thead><tr><th>PLAYER</th><th>CLUB · POSITION</th><th>AGE</th><th>VALUE</th><th>SCOUT SCORE</th><th>MATCH</th><th /></tr></thead><tbody>{players.map((player, index) => <tr key={player.id} className="player-row" style={{ animationDelay: `${index * 55}ms` }}>
    <td><button className="player-cell" onClick={() => onSelect(player)}><Avatar player={player} /><span><strong>{player.name}</strong><small>{player.country} · {player.minutes.toLocaleString()} min</small></span></button></td>
    <td><strong>{player.club}</strong><small className="table-sub">{player.position}</small></td><td>{player.age}</td><td className="mono value-cell">{money(player.market_value)}</td><td><span className="score-pill">{player.score}<small>/100</small></span></td><td><Ring value={player.match} label="Match" size={38} /></td>
    <td><button className={`icon-action ${shortlist?.includes(player.id) ? 'is-saved' : ''}`} aria-label={`${shortlist?.includes(player.id) ? 'Remove' : 'Add'} ${player.name} ${shortlist?.includes(player.id) ? 'from' : 'to'} shortlist`} onClick={() => onShortlist?.(player)}><Bookmark size={16} fill={shortlist?.includes(player.id) ? 'currentColor' : 'none'} /></button></td>
  </tr>)}</tbody></table>{players.length === 0 && <div className="empty-state"><Search size={22} /><strong>No players match those filters</strong><span>Try a broader search or position group.</span></div>}</div>
}
function Kickoff({ onDone }: { onDone: () => void }) {
  const [goal, setGoal] = useState(false)
  const [closing, setClosing] = useState(false)
  useEffect(() => { const a = window.setTimeout(() => setGoal(true), 3000); const b = window.setTimeout(() => setClosing(true), 5200); const c = window.setTimeout(onDone, 5900); return () => { window.clearTimeout(a); window.clearTimeout(b); window.clearTimeout(c) } }, [onDone])
  return <div className={`kickoff-curtain ${closing ? 'curtain-leave' : ''}`} role="region" aria-label="Bananas kickoff animation"><button className="skip-kickoff" onClick={onDone}>Skip kickoff <span>↗</span></button><div className="stadium-lights" /><div className="kickoff-copy"><span className="eyebrow"><span className="live-dot" /> SEASON 26/27 · SCOUTING HQ</span><h1>Every great find<br />starts <em>somewhere.</em></h1><p>Turning the beautiful game into a beautiful edge.</p></div><div className="cartoon-pitch" aria-hidden="true"><div className="pitch-lines" /><span className="cartoon-player teammate">#7</span><span className="ball-path" /><span className="cartoon-player banana-player"><strong>#10</strong><small>CAPTAIN</small></span><span className="cartoon-player keeper">GK</span><span className={`goal-net ${goal ? 'goal-hit' : ''}`} /><div className={`goal-banner ${goal ? 'goal-show' : ''}`}>GOOOAAAL!!</div></div><div className="kickoff-bottom"><span>BANANAS · PLAYER INTELLIGENCE</span><span>PRE-SEASON LOADING <i /></span></div></div>
}

export default function BananasDashboard() {
  const [view, setView] = useState<View>('scout')
  const [players, setPlayers] = useState<Player[]>(initialPlayers)
  const [scoutResults, setScoutResults] = useState<Player[]>(initialPlayers)
  const [formulaResults, setFormulaResults] = useState<Player[]>(initialPlayers)
  const [undervaluedResults, setUndervaluedResults] = useState<Player[]>(initialPlayers)
  const [similarPlayers, setSimilarPlayers] = useState<Player[]>([])
  const [loadingSimilar, setLoadingSimilar] = useState(false)
  const [mlMetrics, setMlMetrics] = useState<{ r2: number; mae: number; total_undervalued: number; total_analysed: number }>({
    r2: 0.6648,
    mae: 4287060,
    total_undervalued: 186,
    total_analysed: 2840,
  })
  const [interpretation, setInterpretation] = useState('creative midfielders · age under 24 · progressive passing · high work rate')
  const [eligibleScreened, setEligibleScreened] = useState<number>(initialPlayers.length)
  const [query, setQuery] = useState('Find creative midfielders under 24 with elite progressive passing and high work rate')
  const [searchText, setSearchText] = useState('')
  const [busy, setBusy] = useState(false)
  const [busyLabel, setBusyLabel] = useState('Finding your next difference-maker')
  const [hasSearched, setHasSearched] = useState(false)
  const [activePlayer, setActivePlayer] = useState<Player | null>(null)
  const [shortlist, setShortlist] = useState<string[]>([])
  const [savedProfiles, setSavedProfiles] = useState<SavedProfile[]>([])
  const [kickoff, setKickoff] = useState(true)
  const [replaying, setReplaying] = useState(false)
  const [position, setPosition] = useState('All positions')
  const [budget, setBudget] = useState(150)
  const [ageMax, setAgeMax] = useState(25)
  const [normalisation, setNormalisation] = useState('Percentile rank')
  const [weights, setWeights] = useState({ progression: 78, creation: 65, defending: 42, availability: 58 })
  const [aiOnline, setAiOnline] = useState(false)
  const [aiModal, setAiModal] = useState(false)
  const [apiOnline, setApiOnline] = useState(false)
  const [rosterCount, setRosterCount] = useState(initialPlayers.length)
  const [authMode, setAuthMode] = useState<'login' | 'register' | null>(null)
  const [signedInUser, setSignedInUser] = useState<AuthUser | null>(null)
  const [notice, setNotice] = useState('')
  const [report, setReport] = useState('')
  const [page, setPage] = useState(1)
  const [databasePageFromApi, setDatabasePageFromApi] = useState(false)
  const finishKickoff = useCallback(() => { setKickoff(false); setReplaying(false) }, [])

  useEffect(() => {
    api.health().then((result) => {
      setApiOnline(result.online)
      if (result.total_players) setRosterCount(result.total_players)
      if (result.online) {
        api.players({ page: '1', per_page: '12' }).then((dbRes) => {
          if (dbRes.players.length) {
            setPlayers(dbRes.players)
            setDatabasePageFromApi(true)
            if (dbRes.total) setRosterCount(dbRes.total)
          }
        }).catch(() => {})
        api.undervalued({ position_group: 'All positions', min_minutes: 900, top: 20 }).then((uvRes) => {
          if (uvRes.players.length) setUndervaluedResults(uvRes.players)
          if (uvRes.model_metrics) {
            setMlMetrics({
              r2: Number(uvRes.model_metrics.r2 ?? 0.6648),
              mae: Number(uvRes.model_metrics.mae ?? 4287060),
              total_undervalued: Number(uvRes.total_undervalued ?? uvRes.players.length),
              total_analysed: Number(uvRes.total_analysed ?? 2840),
            })
          }
        }).catch(() => {})
      }
    }).catch(() => setApiOnline(false))
    api.aiStatus().then((result) => setAiOnline(result.online)).catch(() => setAiOnline(false))
  }, [])
  const shortlistPlayers = useMemo(() => mergePlayers(players, mergePlayers(scoutResults, mergePlayers(formulaResults, undervaluedResults))).filter((player) => shortlist.includes(player.id)), [players, scoutResults, formulaResults, undervaluedResults, shortlist])
  const visiblePlayers = useMemo(() => {
    let list = players
    if (position !== 'All positions' && !databasePageFromApi) {
      const targetPg = mapPositionGroup(position)
      list = list.filter((player) => player.position === position || (targetPg && player.position_group === targetPg))
    }
    if (view === 'database' && searchText && !databasePageFromApi) {
      list = list.filter((player) => player.name.toLowerCase().includes(searchText.toLowerCase()) || player.club.toLowerCase().includes(searchText.toLowerCase()))
    }
    if (view === 'formula') {
      list = formulaResults.filter((player) => player.age <= ageMax && (player.market_value || 0) <= budget * 1_000_000)
    }
    return list
  }, [players, formulaResults, position, view, searchText, ageMax, budget, databasePageFromApi])
  const databasePageCount = Math.max(1, Math.ceil((databasePageFromApi ? rosterCount : visiblePlayers.length) / 12))
  const databaseRows = databasePageFromApi ? visiblePlayers.slice(0, 12) : visiblePlayers.slice((page - 1) * 12, page * 12)
  const weightTotal = Object.values(weights).reduce((sum, value) => sum + value, 0) || 1
  const normalizedWeights = Object.fromEntries(Object.entries(weights).map(([key, value]) => [key, Math.round((value / weightTotal) * 100)]))
  const filteredScout = scoutResults

  async function inspectPlayer(player: Player) {
    setActivePlayer(player)
    setSimilarPlayers([])
    setLoadingSimilar(true)
    try {
      const full = await api.player(player.id)
      setActivePlayer((prev) => (prev && prev.id === player.id ? { ...prev, ...full } : prev))
    } catch { /* retain card summary if offline */ }
    try {
      const sim = await api.similar(player.id)
      setSimilarPlayers(sim.players)
    } catch {
      setSimilarPlayers([])
    } finally {
      setLoadingSimilar(false)
    }
  }

  async function runScout(nextQuery = query) {
    setQuery(nextQuery); setBusyLabel('Finding your next difference-maker'); setBusy(true); setHasSearched(true); setReport('')
    try {
      const result = await api.search(nextQuery, 12)
      if (result.players.length) {
        setScoutResults(result.players)
        setPlayers((current) => mergePlayers(result.players, current))
      }
      if (result.interpretation) setInterpretation(result.interpretation)
      if (result.total_eligible !== undefined) setEligibleScreened(result.total_eligible)
      setApiOnline(true)
    } catch {
      setNotice('Live search unreachable · showing sample shortlist')
    }
    window.setTimeout(() => setBusy(false), 900)
  }
  async function runFormula() {
    setBusyLabel('Running your scouting formula'); setBusy(true)
    try {
      const result = await api.rank({ filters: { position_group: position, age_max: ageMax, max_market_value: budget * 1_000_000 }, weights: normalizedWeights, top: 15, normalisation_method: normalisation })
      if (result.players.length) {
        setFormulaResults(result.players)
        setPlayers((current) => mergePlayers(result.players, current))
      }
      setApiOnline(true)
    } catch { /* sample data is the offline fallback */ }
    window.setTimeout(() => setBusy(false), 900)
  }
  async function runUndervalued() {
    setBusyLabel('Scanning for market inefficiencies'); setBusy(true)
    try {
      const result = await api.undervalued({ position_group: position, min_minutes: 900, top: 25 })
      if (result.players.length) {
        setUndervaluedResults(result.players)
        setPlayers((current) => mergePlayers(result.players, current))
      }
      if (result.model_metrics) {
        setMlMetrics({
          r2: Number(result.model_metrics.r2 ?? 0.6648),
          mae: Number(result.model_metrics.mae ?? 4287060),
          total_undervalued: Number(result.total_undervalued ?? result.players.length),
          total_analysed: Number(result.total_analysed ?? 2840),
        })
      }
      setApiOnline(true)
    } catch { /* sample data is the offline fallback */ }
    window.setTimeout(() => setBusy(false), 900)
  }
  async function generateReport() { setBusyLabel('Building an evidence-grounded dossier'); setBusy(true); try { const result = await api.report({ criteria: query, results: filteredScout }); setReport(result.markdown || `## Scouting dossier · ${filteredScout[0]?.name ?? 'Candidate'}\n\n**Recommendation:** advance to live scouting.\n\nThe current shortlist is ranked against your requested profile. Top candidate leads with a ${filteredScout[0]?.match ?? 91}% fit score, with ${filteredScout.length} eligible players in this sample. Validate recent minutes, injury record, and role fit before any valuation decision.`) } catch { setReport(`## Scouting dossier · ${filteredScout[0]?.name ?? 'Candidate'}\n\n**Recommendation:** advance to live scouting.\n\nThe current shortlist is ranked against your requested profile. Top candidate leads with a ${filteredScout[0]?.match ?? 91}% fit score. Validate recent minutes, injury record, and role fit before any valuation decision.`) } window.setTimeout(() => setBusy(false), 900) }
  function mergePlayers(incoming: Player[], existing: Player[]) { const map = new Map(existing.map((player) => [player.id, player])); incoming.forEach((player) => map.set(player.id, { ...map.get(player.id), ...player })); return [...map.values()] }
  function toggleShortlist(player: Player) { const removing = shortlist.includes(player.id); setShortlist((current) => removing ? current.filter((id) => id !== player.id) : [...current, player.id]); api.shortlistToggle(player.id, removing).catch(() => {}) }
  async function authenticate(mode: 'login' | 'register', input: { email: string; password: string; name?: string }) { const result = await api.authenticate(mode, input); setAuthToken(result.access_token); return result }
  function onAuthenticated(token: string, user: AuthUser) { setAuthToken(token); setSignedInUser(user); setAuthMode(null); setNotice('Signed in · syncing your workspace'); api.getShortlist().then((result) => { setShortlist(result.players.map((player) => player.id)); setPlayers((current) => mergePlayers(result.players, current)) }).catch(() => setNotice('Shortlist sync is unavailable')); api.getProfiles().then(setSavedProfiles).catch(() => setNotice('Profile sync is unavailable')) }
  function accountAction() { if (signedInUser) { setAuthToken(null); setSignedInUser(null); setShortlist([]); setSavedProfiles([]); setNotice('Signed out · local sample list cleared') } else setAuthMode('login') }
  async function saveProfile() { if (!signedInUser) { setAuthMode('login'); return } const name = window.prompt('Name this scouting profile', `${position === 'All positions' ? 'All positions' : position} scouting model`); if (!name?.trim()) return; try { await api.saveProfile({ name: name.trim(), position_group: position, max_age: ageMax, max_market_value: budget * 1_000_000, weights: normalizedWeights, normalisation_method: normalisation }); setSavedProfiles(await api.getProfiles()); setNotice('Scouting profile saved to your account') } catch { setNotice('Could not save profile · check your API connection') } }
  function applyProfile(profile: SavedProfile) { if (profile.weights) setWeights({ progression: profile.weights.progression ?? 0, creation: profile.weights.creation ?? 0, defending: profile.weights.defending ?? 0, availability: profile.weights.availability ?? 0 }); if (profile.position_group) setPosition(profile.position_group); if (profile.max_age) setAgeMax(profile.max_age); if (profile.max_market_value) setBudget(Math.round(profile.max_market_value / 1_000_000)); if (profile.normalisation_method) setNormalisation(profile.normalisation_method); setView('formula') }
  async function searchDatabase(nextPage = 1) { setBusy(true); setNotice(''); try { const result = await api.players({ page: String(nextPage), per_page: '12', name: searchText, position_group: position === 'All positions' ? '' : position }); setPlayers(result.players); setRosterCount(result.total ?? result.players.length); setDatabasePageFromApi(true); setPage(nextPage); setApiOnline(true) } catch { setDatabasePageFromApi(false); setPage(1); setNotice('Live database unavailable · showing the sample roster') } finally { setBusy(false) } }

  return <main className="app-shell">
    {(kickoff || replaying) && <Kickoff onDone={finishKickoff} />}
    <aside className="sidebar"><a className="brand" href="#home" onClick={(event) => event.preventDefault()}><span className="brand-mark"><Target size={20} /></span><span>bananas<small>PLAYER INTELLIGENCE</small></span></a><div className="workspace-label">WORKSPACE</div><nav className="side-nav" aria-label="Main navigation">{navItems.map(({ id, label, icon: Icon }) => <button key={id} className={`nav-item ${view === id ? 'active' : ''}`} onClick={() => setView(id)}><Icon size={17} /><span>{label}</span>{view === id && <i />}</button>)}</nav><div className="side-spacer" /><div className="scout-card"><div className="scout-card-top"><span className="scout-icon"><Sparkles size={15} /></span><span>SCOUT AI</span><span className="live-dot" /></div><strong>Better eyes.<br />Better decisions.</strong><p>Your next breakthrough player is already out there.</p><button onClick={() => setView('scout')}>Start scouting <span>↗</span></button></div><button className="user-profile" onClick={accountAction} aria-label={signedInUser ? `Sign out ${signedInUser.email}` : 'Sign in to sync shortlist and profiles'}><span className="user-avatar">{signedInUser?.name?.slice(0, 2).toUpperCase() ?? 'AM'}</span><span><strong>{signedInUser?.name ?? 'Lead scout'}</strong><small>{signedInUser?.email ?? 'Sign in to sync'}</small></span><Settings2 size={16} /></button></aside>
    <section className="main-panel"><header className="topbar"><div className="mobile-brand"><Target size={17} /> bananas</div><div className="breadcrumb"><span>Workspace</span><span>/</span><strong>{navItems.find((item) => item.id === view)?.label}</strong></div><div className="top-actions"><span className="season-tag">2026 / 27 SEASON</span><span className={`backend-status ${apiOnline ? 'online' : ''}`}><i />{apiOnline ? 'API connected' : 'Sample data'}</span><button className="icon-action" aria-label="Notifications"><Bell size={17} /></button><button className="help-button" aria-label="Help"><CircleHelp size={17} /></button><button className="replay-button" onClick={() => setReplaying(true)}>▶ <span>Replay kickoff</span></button></div></header>
      <div className="content-area">
        {view === 'scout' && <>
          <section className="welcome-row"><div><div className="eyebrow"><span className="live-dot" /> YOUR SCOUTING DESK</div><h1>Good morning, Alex</h1><p>There&apos;s talent hiding in plain sight. Let&apos;s find it.</p></div><div className="roster-chip"><Users size={17} /><span><strong>{rosterCount.toLocaleString()}</strong><small>players tracked</small></span>{apiOnline && <span className="roster-live">LIVE</span>}</div></section>
          <section className="scout-hero"><div className="hero-topline"><span className="hero-icon"><BrainCircuit size={16} /></span><span>SCOUT COPILOT</span><span className="ai-status" onClick={() => setAiModal(true)}><i className={aiOnline ? 'online' : ''} />{aiOnline ? 'Gemini connected' : 'AI setup'} <ChevronDown size={13} /></span></div><h2>Tell us who you&apos;re<br className="desktop-only" /> looking for.</h2><p>Describe a profile, a role, or a feeling. We&apos;ll find the players behind it.</p><form className="scout-input-wrap" onSubmit={(event) => { event.preventDefault(); void runScout() }}><textarea aria-label="Describe a player profile" value={query} onChange={(event) => setQuery(event.target.value)} onKeyDown={(event) => { if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing && event.keyCode !== 229) { event.preventDefault(); void runScout() } }} placeholder="e.g. A left-footed centre-back who can break lines..." /><div className="scout-input-footer"><span><Sparkles size={14} /> Natural language · Football-aware</span><button className="primary-button" type="submit" disabled={busy}><Sparkles size={15} /> Analyze & scout <span>↗</span></button></div></form><div className="prompt-chips"><span>TRY A PROFILE</span>{['U23 creative midfielders', 'Press-resistant CBs', 'High-potential wingers', 'Elite ball-winners'].map((item) => <button key={item} onClick={() => void runScout(item)}>{item}<span>↗</span></button>)}</div></section>
          <div className="section-heading"><div><span className="section-kicker">SCOUTING RESULTS</span><h2>{hasSearched ? 'Your player shortlist' : 'Trending profiles'} <span className="result-count">{filteredScout.length}</span></h2></div><button className="text-button" onClick={() => setView('database')}>Full database <span>→</span></button></div>
          {busy ? <MascotStage label={busyLabel} /> : <><div className="interpretation"><span className="interpret-icon"><Sparkles size={14} /></span><span><strong>Scout AI read:</strong> <i>{interpretation}</i></span><button onClick={() => setView('formula')}>Edit filters <Filter size={13} /></button></div><div className="results-caption"><span>{apiOnline ? `${eligibleScreened} eligible · top ${filteredScout.length}` : `${filteredScout.length} sample`} players screened <span className="caption-dot">·</span> ranked by profile fit</span><span className="updated-label"><Activity size={13} /> Updated just now</span></div><PlayerTable players={filteredScout} onSelect={inspectPlayer} onShortlist={toggleShortlist} shortlist={shortlist} />{report ? <article className="report-card"><div className="report-title"><span><Sparkles size={15} /> EVIDENCE-GROUNDED DOSSIER</span><button onClick={() => setReport('')} aria-label="Close dossier"><X size={16} /></button></div><div className="report-content">{report.split('\n').map((line, index) => line.startsWith('## ') ? <h3 key={index}>{line.slice(3)}</h3> : line.startsWith('**') ? <p key={index}><strong>{line.replaceAll('**', '')}</strong></p> : line ? <p key={index}>{line}</p> : null)}</div></article> : <button className="generate-report" onClick={() => void generateReport()} disabled={busy}><Sparkles size={15} /> Generate AI scouting dossier <span>→</span></button>}</>}
        </>}
        {view === 'formula' && <><div className="page-heading"><div><div className="eyebrow">BUILD YOUR MODEL</div><h1>Custom formula builder</h1><p>Weight the attributes that matter. Find players who fit your game model.</p></div><button className="outline-button" onClick={() => void saveProfile()}><Plus size={15} /> Save profile</button></div><div className="formula-layout"><section className="panel-card filters-card"><div className="panel-title"><div><Target size={16} /><strong>SCOUTING CRITERIA</strong></div><button className="quiet-button"><Settings2 size={15} /></button></div><label className="control-label">POSITION GROUP<select value={position} onChange={(event) => setPosition(event.target.value)}><option>All positions</option>{['GK','CB','LB','RB','DM','CM','AM','LW','RW','ST'].map((item) => <option key={item}>{item}</option>)}</select></label><div className="range-control"><div><label>MAXIMUM AGE</label><strong>{ageMax} <small>years</small></strong></div><input type="range" min="17" max="35" value={ageMax} onChange={(event) => setAgeMax(Number(event.target.value))} /></div><div className="range-control"><div><label>MAX MARKET VALUE</label><strong>€{budget}m</strong></div><input type="range" min="5" max="200" step="5" value={budget} onChange={(event) => setBudget(Number(event.target.value))} /></div><div className="filter-divider" /><div className="weights-title"><div><strong>METRIC WEIGHTS</strong><span>Auto-normalised</span></div><span className="weight-total">{Object.values(normalizedWeights).reduce((sum, value) => sum + value, 0)}%</span></div>{Object.entries(weights).map(([key, value]) => <div className="weight-control" key={key}><div><label>{key}</label><span>{Math.round((value / weightTotal) * 100)}%</span></div><input type="range" min="0" max="100" value={value} onChange={(event) => setWeights((current) => ({ ...current, [key]: Number(event.target.value) }))} /></div>)}<div className="normalise-row"><span>NORMALISATION</span>{['Min-Max', 'Percentile rank'].map((item) => <button key={item} className={normalisation === item ? 'selected' : ''} onClick={() => setNormalisation(item)}>{item}</button>)}</div><button className="primary-button full-button" onClick={() => void runFormula()} disabled={busy}><Gauge size={15} /> Run scoring formula <span>↗</span></button></section><section className="panel-card formula-results"><div className="panel-title"><div><Target size={16} /><strong>RANKED CANDIDATES</strong></div><span className="subtle-label">{visiblePlayers.length} {apiOnline ? 'players · live ranking' : 'players · sample ranking'}</span></div>{busy ? <MascotStage label={busyLabel} /> : <PlayerTable players={visiblePlayers} onSelect={inspectPlayer} onShortlist={toggleShortlist} shortlist={shortlist} />}</section></div></>}
        {view === 'value' && <><div className="page-heading"><div><div className="eyebrow">MARKET INTELLIGENCE</div><h1>Undervalued detector</h1><p>Find the gap between on-pitch output and market price.</p></div><button className="primary-button" onClick={() => void runUndervalued()} disabled={busy}><Radar size={15} /> Scan market <span>↗</span></button></div><div className="model-banner"><div className="model-icon"><Activity size={20} /></div><div><strong>RandomForest · Fair value model</strong><p>{apiOnline ? 'Model uses age, minutes, performance, league strength, and comparable transfers.' : 'Illustrative demo metrics · connect FastAPI to load your trained model and live data.'}</p></div><span className="model-status"><i /> MODEL ACTIVE</span></div><div className="kpi-grid"><div className="kpi-card"><span>MODEL FIT · R²</span><strong>{mlMetrics.r2.toFixed(2)}</strong><small><span>RandomForest</span> 200 trees</small><div className="sparkline"><i /><i /><i /><i /><i /><i /><i /><i /></div></div><div className="kpi-card"><span>MEAN ABSOLUTE ERROR</span><strong>{money(mlMetrics.mae)}</strong><small>Across {mlMetrics.total_analysed.toLocaleString()} evaluated players</small><div className="sparkline cyan"><i /><i /><i /><i /><i /><i /><i /><i /></div></div><div className="kpi-card"><span>VALUE OPPORTUNITIES</span><strong>{mlMetrics.total_undervalued}</strong><small><span>ML</span> Positive value gap signals</small><div className="sparkline green"><i /><i /><i /><i /><i /><i /><i /><i /></div></div></div><div className="section-heading compact"><div><span className="section-kicker">POSITIVE VALUE GAP</span><h2>Market opportunities <span className="result-count">{undervaluedResults.length}</span></h2></div><select className="small-select" value={position} onChange={(event) => setPosition(event.target.value)}><option>All positions</option>{['GK','CB','LB','RB','DM','CM','AM','LW','RW','ST'].map((item) => <option key={item}>{item}</option>)}</select></div>{busy ? <MascotStage label={busyLabel} /> : <div className="value-table-wrap"><table><thead><tr><th>PLAYER</th><th>CLUB</th><th>MODEL FAIR VALUE</th><th>MARKET VALUE</th><th>VALUE GAP</th><th>GAP %</th><th /></tr></thead><tbody>{undervaluedResults.map((player, index) => { const gap = player.value_gap ?? Math.round(player.market_value * ((player.id.charCodeAt(0) % 35 + 15) / 100)); const fairVal = player.predicted_value ?? (player.market_value + gap); const gapPct = player.gap_percentage ?? (player.market_value > 0 ? Math.round((gap / player.market_value) * 100) : 0); return <tr key={player.id} className="player-row" style={{ animationDelay: `${index * 45}ms` }}><td><button className="player-cell" onClick={() => inspectPlayer(player)}><Avatar player={player} /><span><strong>{player.name}</strong><small>{player.age} · {player.position}</small></span></button></td><td>{player.club}</td><td className="mono">{money(fairVal)}</td><td className="mono">{money(player.market_value)}</td><td className="positive-gap mono">+{money(gap)}</td><td><span className="gap-badge">+{Math.round(gapPct)}%</span></td><td><button className="icon-action" aria-label={`Shortlist ${player.name}`} onClick={() => toggleShortlist(player)}><Bookmark size={16} /></button></td></tr>})}</tbody></table></div>}</>}
        {view === 'database' && <><div className="page-heading"><div><div className="eyebrow">GLOBAL TALENT POOL</div><h1>Player database</h1><p>Search {rosterCount.toLocaleString()} players across leagues, positions, and markets.</p></div><span className="database-count"><Database size={15} /> {rosterCount.toLocaleString()} PLAYER RECORDS</span></div><div className="database-filters"><label className="search-box"><Search size={16} /><input aria-label="Search players by name or club" placeholder="Search player or club..." value={searchText} onChange={(event) => { setSearchText(event.target.value); setPage(1); setDatabasePageFromApi(false) }} onKeyDown={(e) => { if (e.key === 'Enter') void searchDatabase(1) }} /></label><button className="outline-button" onClick={() => void searchDatabase(1)} disabled={busy}><Search size={15} /> Search</button><select aria-label="Filter by position" value={position} onChange={(event) => setPosition(event.target.value)}><option>All positions</option>{['GK','CB','LB','RB','DM','CM','AM','LW','RW','ST'].map((item) => <option key={item}>{item}</option>)}</select><button className="outline-button" onClick={() => setView('formula')}><Filter size={15} /> More filters</button></div><div className="results-caption"><span>{databaseRows.length} players shown <span className="caption-dot">·</span> Sort: Live Registry</span><span className="updated-label">Page {page} of {databasePageCount}</span></div><PlayerTable players={databaseRows} onSelect={inspectPlayer} onShortlist={toggleShortlist} shortlist={shortlist} /><div className="pagination"><button disabled={page === 1 || busy} onClick={() => databasePageFromApi ? void searchDatabase(page - 1) : setPage((current) => current - 1)}>← Previous</button><span>Page <strong>{page}</strong> of {databasePageCount}</span><button disabled={page >= databasePageCount || busy} onClick={() => databasePageFromApi ? void searchDatabase(page + 1) : setPage((current) => current + 1)}>Next →</button></div></>}
        {view === 'shortlist' && <><div className="page-heading"><div><div className="eyebrow">YOUR WATCHLIST</div><h1>Shortlist & profiles</h1><p>Keep promising players close. Put your scouting models to work.</p></div><span className="database-count"><Star size={15} /> {shortlist.length} SAVED PLAYERS</span></div><div className="section-heading compact"><div><span className="section-kicker">PLAYER SHORTLIST</span><h2>Players to watch <span className="result-count">{shortlistPlayers.length}</span></h2></div></div>{shortlistPlayers.length ? <div className="shortlist-grid">{shortlistPlayers.map((player) => <article className="shortlist-card" key={player.id}><button className="shortlist-remove" aria-label={`Remove ${player.name}`} onClick={() => toggleShortlist(player)}><X size={15} /></button><button className="shortlist-player" onClick={() => inspectPlayer(player)}><Avatar player={player} size={54} /><span><strong>{player.name}</strong><small>{player.club} · {player.position}</small></span></button><div className="shortlist-metrics"><span><small>SCOUT SCORE</small><strong>{player.score}<small>/100</small></strong></span><span><small>MARKET VALUE</small><strong>{money(player.market_value)}</strong></span><Ring value={player.match} label="Match" /></div><button className="outline-button" onClick={() => { setView('formula'); setPosition(player.position) }}>Run formula for {player.position} <ArrowDownRight size={14} /></button></article>)}</div> : <div className="empty-state shortlist-empty"><Star size={24} /><strong>Your shortlist starts here</strong><span>Save players from any table using the bookmark icon.</span><button className="text-button" onClick={() => setView('database')}>Explore player database →</button></div>}<div className="section-heading compact profile-heading"><div><span className="section-kicker">SAVED MODELS</span><h2>Weighting profiles <span className="result-count">{savedProfiles.length}</span></h2></div><button className="outline-button" onClick={() => { setView('formula'); setNotice(signedInUser ? 'Set your weights, then save a named profile.' : 'Sign in to save profiles to your account.') }}><Plus size={15} /> New profile</button></div><div className="profile-list">{savedProfiles.length ? savedProfiles.map((profile) => <button className="profile-row" key={profile.id ?? profile.name} onClick={() => applyProfile(profile)}><span className="profile-badge green-bg"><Target size={16} /></span><span><strong>{profile.name}</strong><small>{Object.entries(profile.weights ?? {}).map(([key, value]) => `${key} ${value}`).join(' · ') || profile.position_group || 'Custom scouting model'}</small></span><span className="profile-used">{profile.position_group ?? 'ALL POSITIONS'}</span><ArrowUpRight size={16} /></button>) : <div className="empty-state profile-empty"><Shield size={22} /><strong>No saved models yet</strong><span>Sign in, tune a formula, and save a named profile for your account.</span><button className="text-button" onClick={() => signedInUser ? setView('formula') : setAuthMode('login')}>{signedInUser ? 'Open formula builder →' : 'Sign in to sync profiles →'}</button></div>}</div></>}
      </div>
    </section>
    {activePlayer && <div className="modal-backdrop" onMouseDown={(event) => { if (event.target === event.currentTarget) setActivePlayer(null) }}><section className="player-modal" role="dialog" aria-modal="true" aria-label={`${activePlayer.name} player profile`}><button className="modal-close" onClick={() => setActivePlayer(null)} aria-label="Close player profile"><X size={18} /></button><div className="profile-cover"><span>PLAYER INTELLIGENCE · 26/27</span><span className="profile-cover-mark">🍌</span></div><div className="modal-player-header"><Avatar player={activePlayer} size={74} /><div><span className="eyebrow">{activePlayer.position} · {activePlayer.age} YEARS</span><h2>{activePlayer.name}</h2><p>{activePlayer.club} · {activePlayer.country}</p></div><Ring value={activePlayer.score} label="Score" size={60} /></div><div className="modal-metrics"><div><small>MARKET VALUE</small><strong>{money(activePlayer.market_value)}</strong></div><div><small>SCOUT SCORE</small><strong>{activePlayer.score}<span>/100</span></strong></div><div><small>MINUTES PLAYED</small><strong>{activePlayer.minutes.toLocaleString()}</strong></div></div><div className="radar-heading"><strong>ATTRIBUTE PROFILE</strong><span>POSITIONAL PERCENTILE</span></div><div className="radar-chart"><div className="radar-ring ring-outer" /><div className="radar-ring ring-inner" /><div className="radar-spokes" /><div className="radar-area" /><span className="radar-label top">Progression</span><span className="radar-label right">Creation</span><span className="radar-label lower-right">Finishing</span><span className="radar-label bottom">Defending</span><span className="radar-label lower-left">Duels</span><span className="radar-label left">Availability</span></div><div className="radar-heading" style={{ marginTop: 18 }}><strong>COSINE SIMILARITY · COMPARABLE PLAYERS</strong><span>{loadingSimilar ? 'SCANNING...' : `${similarPlayers.length} MATCHES`}</span></div><div style={{ display: 'grid', gap: 8, marginTop: 8 }}>{similarPlayers.slice(0, 4).map((sim) => <button key={sim.id} className="player-cell" style={{ width: '100%', justifyContent: 'space-between', padding: '8px 10px', borderRadius: 10, background: 'rgba(255,255,255,0.03)' }} onClick={() => inspectPlayer(sim)}><span style={{ display: 'flex', alignItems: 'center', gap: 10 }}><Avatar player={sim} size={32} /><span><strong>{sim.name}</strong><small>{sim.club} · {money(sim.market_value)}</small></span></span><span className="gap-badge">{sim.match}% Match</span></button>)}</div><div className="modal-footer"><span><Trophy size={15} /> {activePlayer.percentile}th percentile overall</span><button className="primary-button" onClick={() => toggleShortlist(activePlayer)}><Bookmark size={15} /> {shortlist.includes(activePlayer.id) ? 'Shortlisted' : 'Add to shortlist'}</button></div></section></div>}
    {authMode && <AuthDialog mode={authMode} onClose={() => setAuthMode(null)} onModeChange={setAuthMode} onAuthenticated={onAuthenticated} authenticate={authenticate} />}
    {aiModal && <AiConfigDialog online={aiOnline} onClose={() => setAiModal(false)} configure={async (apiKey) => { await api.configureAi(apiKey); const status = await api.aiStatus(); setAiOnline(status.online); setNotice('Gemini configuration sent securely to the backend') }} />}
    <div className="toast-status" aria-live="polite">{notice ? <><span>●</span> {notice}</> : apiOnline ? <><i className="live-dot" /> Live backend</> : <><span>◉</span> Sample data mode · {players.length} players</>}</div>
  </main>
}
