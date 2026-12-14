# 🍌⚽ Vercel v0 / Vercel Full-Stack Prompt for **Bananas**

> **How to use this file**:
> 1. Go to **[https://v0.dev](https://v0.dev)** (Vercel's AI full-stack builder).
> 2. Copy everything inside the **"PROMPT TO PASTE INTO VERCEL"** box below and paste it into v0.
> 3. Once generated, click **"Download / Export Code"** (Zip or single-file export) and upload/save it into this workspace — we can integrate it directly with your live FastAPI + Render backend!

---

## 📋 PROMPT TO PASTE INTO VERCEL

```text
Build an extraordinary, ultra-interactive full-stack web application called **Bananas** — an AI-Powered Football Scouting & Player Intelligence Platform.

### 1. Visual Theme, Branding & Color System
- **Platform Name**: `Bananas` (Logo: glowing Banana + Soccer Ball `🍌⚽`).
- **Palette**: Dark Stadium Midnight (`#090d16` background, `#111827` glassmorphic cards, `#182235` elevated surfaces) accented with Electric Banana Gold (`#facc15`), Pitch Emerald (`#10b981`), and Telemetry Cyan (`#06b6d4`).
- **Typography**: Clean modern geometric sans (`Inter` or `Plus Jakarta Sans`) + `JetBrains Mono` for player scores, percentiles, and € valuations.

### 2. Signature Animations & Cartoonish Football Experience (MANDATORY)
1. **Cartoonish Football Kickoff Goal Intro Curtain (On Page Load + Replayable)**:
   - Immediately upon opening the website, display an interactive full-screen stadium pitch curtain with custom animated SVG cartoonish football characters playing football:
     - A cartoon teammate (#7 in emerald jersey) dribbles and passes a spinning soccer ball across a striped green pitch.
     - **Captain Banana #10** (a lively cartoonish footballer wearing a bright yellow banana jersey & headband) sprints onto the pass, winds back his kicking leg, and launches a curving rocket shot past a diving cartoon goalkeeper!
     - As the ball ripples the goal net, burst confetti particles and pop a comic banner **`GOOOAAAL!! 🍌⚽`**, then smoothly lift/fade the stadium curtain to unveil the **Bananas** dashboard below.
     - Include a `Skip Kickoff ⏭️` button at top-right and a `🎬 Replay Kickoff` button in the main navbar.
2. **Random Animated Football Mascots During Searching & Scouting**:
   - Whenever the user clicks **Analyze & Scout**, **Run Scoring Formula**, **Scan Undervalued ML**, or **Generate AI Report**, render an animated mascot stage directly in the active view featuring playful bouncing/juggling cartoon football mascots (**Captain Banana #10** juggling a spinning ball, **Scout Fox** sprinting with binoculars, **Coach Clipboard** cheering, and **Radar Keeper** diving) with cycling live commentary subtitles until results smoothly slide in with staggered Framer Motion row animations!
3. **Interactive Micro-Interactions**:
   - Smooth tab transitions (`layoutId` shared pill indicator), hover glow on player cards, animated circular progress rings for Match % and Composite Score, and smooth radar chart draw animations.

### 3. Player Profile Pictures Everywhere (100% Coverage)
- EVERY single player across ALL views (Natural Language Scout results, Custom Formula Builder table, Undervalued ML table, Player Database table, Shortlist cards, Similar Players modal, and Player Detail header) MUST display a circular profile picture (`36x36px` in tables, `64x64px` in modals, `border: 2px solid #facc15`) directly in front of the player's name using `player.image_url`, with a clean SVG initials fallback if an image fails to load.

### 4. Live Render Backend & Full-Stack API Integration (`https://bananas-football-scout.onrender.com`)
Connect directly to my **already deployed & live FastAPI backend at `https://bananas-football-scout.onrender.com`** (default `NEXT_PUBLIC_API_BASE` to `https://bananas-football-scout.onrender.com`):
- Create clean Next.js App Router backend proxy route handlers (`/app/api/bananas/[...path]/route.ts`) forwarding GET/POST/PUT/DELETE requests (and `Authorization` JWT headers) directly to `${process.env.NEXT_PUBLIC_API_BASE || "https://bananas-football-scout.onrender.com"}`, eliminating CORS/mixed-content issues cleanly.
- Handle Render free-tier cold starts gracefully (show a friendly mascot "Waking up stadium servers..." banner if `/health` takes >3s and auto-retry).
- Integrate all live endpoints from `https://bananas-football-scout.onrender.com`:
- `GET /health` — Backend online status & total player count (`3,000 Players`).
- `GET /scouting/ai-status` & `POST /scouting/ai-config` — Live Google Gemini AI status badge + API key configuration modal.
- `POST /scouting/search` — Body `{ query: string, top: number }`. Displays AI Query Translation chips (applied filters + metric weights), total eligible screened, and ranked candidates with per-stat score breakdown bars.
- `POST /scouting/report` — Body `{ criteria, results }`. Opens an Evidence-Grounded Markdown Scouting Dossier card.
- `POST /rank` — Body `{ filters, weights, top, normalisation_method }`. Custom weighted formula runner with interactive sliders.
- `GET /scouting/undervalued?position_group=&min_minutes=900&top=25` — RandomForest ML Fair Value vs Listed Market Value detector showing `R²`, `MAE`, Value Gap € and Gap %.
- `GET /players?page=&per_page=&name=&position_group=&max_market_value=` & `GET /players/{id}` — Full 3,000-player searchable 2026 directory + Player Profile Modal with bio, per-90 metrics, interactive 6-axis Radar Chart, and `GET /scouting/similar/{id}` Cosine Similarity comparisons.
- `POST /auth/register`, `POST /auth/login`, `GET/POST /profiles`, `GET/POST/DELETE /shortlist` — JWT-authenticated scouting analyst shortlists and saved weighting profiles.

### 5. Navigation & Layout (5 Interactive Workspaces)
1. **🧠 Natural Language Scout** (Hero search textarea, 4 clickable preset chips, mascot scouting loader, AI interpretation chips, ranked results table with player photos + grounded AI dossier generator).
2. **⚖️ Custom Formula Builder** (Position selector, age/minutes/budget filters, Min-Max vs Percentile-Rank toggle, live auto-normalised sliders, save profile button, live ranked table with pictures).
3. **💎 Undervalued ML Detector** (KPI cards for RandomForest Architecture, `R²`, `MAE`, filters, table highlighting positive value gaps with player pictures).
4. **📋 Player Database** (Instant search, position & budget filters, paginated 3,000-player roster with photos in front of every name).
5. **⭐ Shortlist & Profiles** (Saved player shortlist cards with photos + one-click executable saved custom weighting profiles).

### 6. Output Format Request
Structure all frontend components, SVG cartoon animations, Next.js API proxy routes (`/app/api/bananas/[...path]/route.ts`), and typed client helpers (`lib/bananasApi.ts`) pointing to `https://bananas-football-scout.onrender.com` cleanly into exportable files (`package.json`, `.env.example`, and an integration README) so I can either deploy directly on Vercel OR upload the exported file/zip back into my project repository for integration.
```
