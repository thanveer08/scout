# Bananas · FastAPI integration

Bananas is a Next.js 16 App Router scouting interface with a server-side API proxy and a sample-data fallback. The UI works without a backend; live scouting and persistence require your FastAPI service.

## Configure

Set `NEXT_PUBLIC_API_BASE` to the origin of your FastAPI service. Copy `.env.example` to `.env.local` for local development, or set the same variable in the Vercel project environment. Example:

```env
NEXT_PUBLIC_API_BASE=https://your-scouting-api.onrender.com
```

The proxy is available at `/api/bananas/[...path]`. It forwards `GET`, `POST`, and `DELETE` requests to the configured API origin, preserves query parameters, and returns JSON. Browser code calls only the same-origin Next.js proxy. The proxy times out after 15 seconds. Configure CORS on FastAPI only if you also call it directly from another client.

## FastAPI endpoints

| Method | Path | Expected request / response |
| --- | --- | --- |
| GET | `/health` | `{ "online": true, "total_players": 3000 }` |
| GET | `/scouting/ai-status` | `{ "online": true, "provider": "Gemini" }` (also accepts `configured` or `status: "ready"`) |
| POST | `/scouting/ai-config` | AI configuration payload; keep provider secrets server-side |
| POST | `/scouting/search` | Request `{ "query": "...", "top": 10 }`; return `{ "players": [...] }` or `{ "results": [...] }` |
| POST | `/scouting/report` | Request `{ "criteria": "...", "results": [...] }`; return `{ "markdown": "..." }` |
| POST | `/rank` | `{ "filters": {}, "weights": {}, "top": 10, "normalisation_method": "Percentile rank" }`; return `{ "players": [...] }` |
| GET | `/scouting/undervalued` | Query `position_group`, `min_minutes`, `top`; return `{ "players": [...] }` |
| GET | `/players` | Query `page`, `per_page`, `name`, `position_group`, `max_market_value`; return `{ "players": [...], "total": 3000 }` |
| GET | `/players/{id}` | Return a player profile |
| GET | `/scouting/similar/{id}` | Return `{ "players": [...] }` |
| POST | `/auth/register`, `/auth/login` | Registration/login payloads; implement JWT issuance and validation in FastAPI |
| GET/POST | `/profiles` | Read or save the authenticated analyst's scoring profiles |
| GET/POST/DELETE | `/shortlist` | Read, add, or remove the authenticated analyst's shortlist |

Player records should include `id`, `name`, `age`, `position`, `club`, `country`, `market_value` (number in euros), `score`, `match`, `minutes`, `goals`, `assists`, and `percentile`. `image_url` is optional; the interface displays an initials fallback when images are absent or fail. Keep API response property names consistent with this contract, or adapt `lib/bananasApi.ts`.

## Security and production notes

The proxy deliberately does not accept a destination URL from the browser, so clients cannot choose an arbitrary upstream host. It forwards JSON and only the `Authorization` bearer header to the configured upstream over HTTPS. Authentication is owned by FastAPI: protect shortlist/profile endpoints there, verify JWTs on each request, validate writable fields, and scope saved records to the authenticated user. The client keeps the JWT in memory only; re-authentication is needed after a full page reload. The AI configuration modal posts a Gemini key in the request body to the same-origin proxy; the key is not saved in browser storage, URL parameters, or app logs. FastAPI must validate it, store it in a secure secret store, and never echo it in responses. Do not expose provider API keys in `NEXT_PUBLIC_*` variables.

When the API is unreachable, dashboard views use an in-memory sample roster to keep the UI demonstrable. Sample data is not persisted, is not a full 3,000-player data set, and is not evidence for recruitment decisions. Live data and durable user profiles/shortlists require the configured backend.

## Run and export

This project uses Next.js App Router, React, TypeScript, Tailwind CSS v4, and Lucide icons. The existing `package.json` contains the development scripts and dependencies. Use the project package manager to install dependencies, then run the `dev` script. Deploy on Vercel and set `NEXT_PUBLIC_API_BASE` for the deployment environment. Upload the project or connect its GitHub repository to use it as a starting point for integration.
