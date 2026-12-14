export type StatContribution = {
  stat_name: string
  raw_value?: number | null
  normalised_value: number
  weight: number
  weighted_score: number
  direction?: string
}

export type Player = {
  id: string
  name: string
  age: number
  position: string
  position_group?: string
  club: string
  country: string
  market_value: number
  predicted_value?: number
  value_gap?: number
  gap_percentage?: number
  score: number
  match: number
  image_url?: string
  minutes: number
  goals: number
  assists: number
  percentile: number
  shortlist_entry_id?: number
  contributions?: StatContribution[]
  raw?: Record<string, unknown>
}

export type SavedProfile = {
  id?: string
  profile_id?: number
  name: string
  description?: string
  position_group?: string
  max_age?: number
  max_market_value?: number
  weights?: Record<string, number>
  filters?: Record<string, unknown>
  normalisation_method?: string
}

export type SearchMeta = {
  players: Player[]
  interpretation?: string
  source?: string
  model?: string
  total_eligible?: number
  weights_used?: Record<string, number>
  filters_applied?: Record<string, unknown>
  filters?: unknown
}

export type UndervaluedMeta = {
  players: Player[]
  total_analysed?: number
  total_undervalued?: number
  model_metrics?: {
    r2?: number
    mae?: number
    rmse?: number
    train_size?: number
    test_size?: number
  }
}

const API_ROOT = '/api/bananas'
let authToken: string | null = null

export function setAuthToken(token: string | null) {
  authToken = token
}

const POSITION_GROUP_MAP: Record<string, string> = {
  GK: 'goalkeeper',
  CB: 'defender',
  LB: 'defender',
  RB: 'defender',
  LWB: 'defender',
  RWB: 'defender',
  DM: 'midfielder',
  CDM: 'midfielder',
  CM: 'midfielder',
  AM: 'midfielder',
  CAM: 'midfielder',
  LM: 'midfielder',
  RM: 'midfielder',
  LW: 'forward',
  RW: 'forward',
  ST: 'forward',
  CF: 'forward',
  goalkeeper: 'goalkeeper',
  defender: 'defender',
  midfielder: 'midfielder',
  forward: 'forward',
}

export function mapPositionGroup(pos?: string): string | undefined {
  if (!pos || pos === 'All positions') return undefined
  return POSITION_GROUP_MAP[pos] ?? POSITION_GROUP_MAP[pos.toUpperCase()] ?? undefined
}

const STAT_KEY_MAP: Record<string, string> = {
  progression: 'progressive_passing',
  creation: 'key_passes',
  defending: 'tackles',
  availability: 'minutes',
}

function mapWeightsForBackend(weights: Record<string, number>): Record<string, number> {
  const mapped: Record<string, number> = {}
  for (const [k, v] of Object.entries(weights)) {
    if (v > 0) {
      const targetKey = STAT_KEY_MAP[k] ?? k
      mapped[targetKey] = (mapped[targetKey] ?? 0) + v
    }
  }
  if (Object.keys(mapped).length === 0) {
    return { progressive_passing: 0.4, key_passes: 0.3, tackles: 0.3 }
  }
  return mapped
}

function mapNormMethod(method?: string): 'min_max' | 'percentile' {
  if (!method) return 'min_max'
  const low = method.toLowerCase()
  return low.includes('percentile') ? 'percentile' : 'min_max'
}

function normalizePlayer(raw: Record<string, any>): Player {
  const statsArr = Array.isArray(raw.season_stats) ? raw.season_stats : []
  const latest = statsArr[0] ?? {}
  const mv = Number(raw.market_value_eur ?? raw.actual_value_eur ?? raw.market_value ?? 0)
  const rawScore = Number(
    raw.total_score ?? raw.similarity_percentage ?? raw.score ?? (mv > 0 ? Math.min(97, 68 + Math.log10(mv / 1_000_000 + 1) * 12) : 78),
  )
  const score = Math.max(1, Math.min(100, Math.round(rawScore)))
  const match = Math.max(1, Math.min(100, Math.round(Number(raw.similarity_percentage ?? raw.total_score ?? raw.match ?? score))))

  return {
    id: String(raw.player_id ?? raw.id ?? Math.random().toString(36).slice(2)),
    name: String(raw.name ?? raw.player_name ?? 'Unknown Player'),
    age: Number(raw.age ?? 22),
    position: String(raw.position ?? raw.player_position ?? raw.position_group ?? 'CM'),
    position_group: raw.position_group ? String(raw.position_group) : undefined,
    club: String(raw.current_club_name ?? raw.player_club ?? raw.club ?? 'Free Agent'),
    country: String(raw.nationality ?? raw.country ?? 'Intl'),
    market_value: mv,
    predicted_value: raw.predicted_value_eur !== undefined ? Number(raw.predicted_value_eur) : undefined,
    value_gap: raw.value_gap_eur !== undefined ? Number(raw.value_gap_eur) : undefined,
    gap_percentage: raw.gap_percentage !== undefined ? Number(raw.gap_percentage) : undefined,
    score,
    match,
    image_url: typeof raw.image_url === 'string' ? raw.image_url : undefined,
    minutes: Number(latest.minutes_played ?? raw.minutes_played ?? raw.minutes ?? 1850),
    goals: Number(latest.goals ?? raw.goals ?? 0),
    assists: Number(latest.assists ?? raw.assists ?? 0),
    percentile: score,
    shortlist_entry_id: typeof raw.id === 'number' && raw.player_id !== undefined ? raw.id : undefined,
    contributions: Array.isArray(raw.contributions) ? raw.contributions : undefined,
    raw,
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_ROOT}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(authToken ? { Authorization: `Bearer ${authToken}` } : {}),
      ...init?.headers,
    },
    cache: 'no-store',
  })
  if (!response.ok) {
    const text = await response.text().catch(() => '')
    throw new Error(text || `Bananas API returned ${response.status}`)
  }
  if (response.status === 204) return undefined as T
  return response.json() as Promise<T>
}

export const api = {
  async authenticate(
    mode: 'login' | 'register',
    input: { email: string; password: string; name?: string },
  ): Promise<{ access_token: string; user: { id?: string; name?: string; email: string } }> {
    const body =
      mode === 'register'
        ? {
            email: input.email,
            username: (input.name && input.name.trim()) || input.email.split('@')[0],
            password: input.password,
          }
        : { email: input.email, password: input.password }

    const res = await request<any>(`/auth/${mode}`, {
      method: 'POST',
      body: JSON.stringify(body),
    })
    return {
      access_token: res.access_token,
      user: {
        id: res.user?.user_id ? String(res.user.user_id) : undefined,
        name: res.user?.username ?? res.user?.name ?? input.email.split('@')[0],
        email: res.user?.email ?? input.email,
      },
    }
  },

  async getShortlist(): Promise<{ players: Player[] }> {
    const res = await request<any[]>('/shortlist')
    const items = Array.isArray(res) ? res : []
    return { players: items.map(normalizePlayer) }
  },

  async getProfiles(): Promise<SavedProfile[]> {
    const res = await request<any[]>('/profiles')
    const items = Array.isArray(res) ? res : []
    return items.map((p) => ({
      id: String(p.profile_id ?? p.id ?? p.name),
      profile_id: p.profile_id,
      name: p.name,
      description: p.description,
      position_group: p.filters?.position_group,
      max_age: p.filters?.max_age,
      max_market_value: p.filters?.max_market_value,
      weights: p.weights,
      filters: p.filters,
      normalisation_method: p.normalisation_method,
    }))
  },

  async saveProfile(input: {
    name: string
    position_group: string
    max_age: number
    max_market_value: number
    weights: Record<string, number>
    normalisation_method: string
  }): Promise<void> {
    const pg = mapPositionGroup(input.position_group)
    await request('/profiles', {
      method: 'POST',
      body: JSON.stringify({
        name: input.name,
        description: `Custom formula (${input.position_group})`,
        weights: mapWeightsForBackend(input.weights),
        filters: {
          ...(pg ? { position_group: pg } : {}),
          max_age: input.max_age,
          max_market_value: input.max_market_value,
          min_minutes: 450,
        },
        normalisation_method: mapNormMethod(input.normalisation_method),
        top_n: 20,
      }),
    })
  },

  async health(): Promise<{ online: boolean; total_players?: number }> {
    try {
      const res = await request<{ status?: string; players_in_db?: number; online?: boolean }>('/health')
      return {
        online: res.status === 'healthy' || Boolean(res.online),
        total_players: res.players_in_db,
      }
    } catch {
      return { online: false }
    }
  },

  async aiStatus(): Promise<{ online: boolean; provider?: string; model?: string }> {
    try {
      const res = await request<{ connected?: boolean; online?: boolean; model?: string; provider?: string }>(
        '/scouting/ai-status',
      )
      return {
        online: Boolean(res.connected ?? res.online),
        provider: res.provider,
        model: res.model,
      }
    } catch {
      return { online: false }
    }
  },

  async configureAi(apiKey: string): Promise<void> {
    await request('/scouting/ai-config', {
      method: 'POST',
      body: JSON.stringify({ api_key: apiKey, model_name: 'gemini-3.6-flash' }),
    })
  },

  async search(query: string, top = 12): Promise<SearchMeta> {
    const res = await request<any>('/scouting/search', {
      method: 'POST',
      body: JSON.stringify({ query, top }),
    })
    const list = Array.isArray(res.players) ? res.players : []
    return {
      players: list.map(normalizePlayer),
      interpretation: res.interpretation,
      source: res.source,
      model: res.model,
      total_eligible: res.total_eligible,
      weights_used: res.weights_used,
      filters_applied: res.filters_applied,
      filters: res.filters_applied,
    }
  },

  async report(body: { criteria: Record<string, unknown> | string; results: Player[] }): Promise<{ markdown?: string }> {
    const criteriaObj =
      typeof body.criteria === 'string' ? { query: body.criteria } : body.criteria
    const rawResults = body.results.slice(0, 5).map((p) =>
      p.raw
        ? p.raw
        : {
            player_id: Number(p.id) || 0,
            name: p.name,
            age: p.age,
            position: p.position,
            current_club_name: p.club,
            market_value_eur: p.market_value,
            total_score: p.score,
            data_coverage: 1.0,
            contributions: p.contributions ?? [],
          },
    )
    const res = await request<{ report?: string; markdown?: string }>('/scouting/report', {
      method: 'POST',
      body: JSON.stringify({ criteria: criteriaObj, results: rawResults }),
    })
    return { markdown: res.report ?? res.markdown }
  },

  async rank(body: {
    filters: { position_group?: string; age_max?: number; max_market_value?: number }
    weights: Record<string, number>
    top: number
    normalisation_method: string
  }): Promise<{ players: Player[] }> {
    const pg = mapPositionGroup(body.filters.position_group)
    const payload = {
      filters: {
        ...(pg ? { position_group: pg } : {}),
        ...(body.filters.age_max ? { max_age: body.filters.age_max } : {}),
        ...(body.filters.max_market_value ? { max_market_value: body.filters.max_market_value } : {}),
        min_minutes: 450,
      },
      weights: mapWeightsForBackend(body.weights),
      top: body.top,
      normalisation_method: mapNormMethod(body.normalisation_method),
    }
    const res = await request<any>('/rank', {
      method: 'POST',
      body: JSON.stringify(payload),
    })
    const list = Array.isArray(res.players) ? res.players : []
    return { players: list.map(normalizePlayer) }
  },

  async undervalued(params: {
    position_group: string
    min_minutes: number
    top: number
  }): Promise<UndervaluedMeta> {
    const pg = mapPositionGroup(params.position_group)
    const qs = new URLSearchParams({
      min_minutes: String(params.min_minutes || 900),
      top: String(params.top || 25),
      ...(pg ? { position_group: pg } : {}),
    })
    const res = await request<any>(`/scouting/undervalued?${qs}`)
    const list = Array.isArray(res.players) ? res.players : []
    return {
      players: list.map(normalizePlayer),
      total_analysed: res.total_analysed,
      total_undervalued: res.total_undervalued,
      model_metrics: res.model_metrics,
    }
  },

  async players(params: Record<string, string>): Promise<{ players: Player[]; total?: number }> {
    const cleaned: Record<string, string> = {}
    for (const [k, v] of Object.entries(params)) {
      if (!v) continue
      if (k === 'position_group') {
        const mapped = mapPositionGroup(v)
        if (mapped) cleaned[k] = mapped
      } else {
        cleaned[k] = v
      }
    }
    const res = await request<any>(`/players?${new URLSearchParams(cleaned)}`)
    const list = Array.isArray(res.players) ? res.players : []
    return { players: list.map(normalizePlayer), total: res.total }
  },

  async player(id: string): Promise<Player> {
    const res = await request<any>(`/players/${encodeURIComponent(id)}`)
    return normalizePlayer(res)
  },

  async similar(id: string): Promise<{ players: Player[] }> {
    const res = await request<any>(`/scouting/similar/${encodeURIComponent(id)}?top=6`)
    const list = Array.isArray(res.similar_players)
      ? res.similar_players
      : Array.isArray(res.players)
        ? res.players
        : []
    return { players: list.map(normalizePlayer) }
  },

  async shortlistToggle(playerId: string, remove = false): Promise<void> {
    if (remove) {
      const current = await request<any[]>('/shortlist')
      const entry = (Array.isArray(current) ? current : []).find(
        (item) => String(item.player_id) === String(playerId),
      )
      if (entry?.id !== undefined) {
        await request(`/shortlist/${entry.id}`, { method: 'DELETE' })
      }
      return
    }
    await request('/shortlist', {
      method: 'POST',
      body: JSON.stringify({
        player_id: Number(playerId),
        note: 'Bookmarked via Bananas Scouting Desk',
      }),
    })
  },
}
