# 07 · Architecture

**Bottom line:** a Next.js web app forwards every request to a Python FastAPI engine. The engine is the only thing that knows the secret, calls the LLM and touches Postgres. A scheduler pings the engine to build crowd maps. All of this is Proposed (D-005, D-006, D-007, D-014).

## 1. Picture
```
Browser
  │ HTTPS
  ▼
Next.js on Vercel ── web/app/api/* route handlers (add X-Engine-Key, X-Player-Id from the pid cookie)
  │ HTTPS (server to server)
  ▼
Engine: FastAPI, Python 3.12, one always-on container
  ├─ core/    pure game rules and scoring
  ├─ llm/     Anthropic client, prompts, schemas, cost guard
  ├─ embed/   sentence-transformers model in memory, cosine search
  ├─ jobs/    labeling worker (asyncio queue), aggregates
  └─ store/   Postgres access
  │
  ▼
Supabase Postgres (RLS on, server-only access)

Scheduler (GitHub Actions cron, hourly + every 5 min) ── POST /v1/admin/jobs/aggregate
Pipeline scripts (run by hand on a laptop) ── load candidates, pre-warm openers, schedule secrets
```

## 2. Why this shape
- **Python engine:** the hard parts (LLM calls, embeddings, scoring math, evals) are easiest in Python, and it's David's strongest language for this. It also makes a good ML portfolio piece.
- **Next.js web:** a fast, good-looking UI with free hosting. The friend owns it.
- **One contract (`06-api.md`):** each half can be built and tested against a fake of the other.
- **No pgvector:** a few thousand groups per category fit in memory, and brute-force cosine search takes well under a millisecond (D-006).

## 3. Environment variables
| Variable | Where | Meaning |
|---|---|---|
| `DATABASE_URL` | engine | Supabase Postgres connection string (server only) |
| `ANTHROPIC_API_KEY` | engine | LLM provider key. Set a monthly spend limit in the provider console too. |
| `LLM_MODEL_FAST` | engine | Model for classify, verify and label (default `claude-haiku-5-5`) |
| `LLM_MODEL_STRONG` | engine | Model for disputes only (default `claude-sonnet-5-5`) |
| `DAILY_LLM_BUDGET_USD` | engine | Hard daily cap. The client refuses calls after it's spent. |
| `EMBEDDING_MODEL` | engine | `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions) |
| `ENGINE_SHARED_SECRET` | engine, web | Authenticates web-to-engine calls |
| `ADMIN_KEY` | engine, scheduler | Admin endpoints |
| `TIMEZONE` | engine | `America/Los_Angeles` |
| `LAUNCH_DATE` | engine | Puzzle #1's date |
| `MAX_PARALLEL_LABEL_CALLS` | engine | Default 5 |
| `LABEL_CHUNK_SIZE` | engine | Default 100 |
| `ENGINE_URL` | web | Engine base URL |
| `NEXT_PUBLIC_SITE_URL` | web | Public site URL for share text |

Check current model ids and prices at docs.claude.com before setting them. Prices live in `engine/llm/prices.toml` (USD per million input and output tokens per model). That file is committed, since it isn't secret.

## 4. Cost model
Estimates to replace with real `cost_log` numbers in M1:

| Call | Input tokens | Output tokens | When |
|---|---|---|---|
| A classify | ~400 | ~60 | Each new raw text (cache miss) |
| B verify | ~350 | ~30 | New raw text with close neighbors |
| C label secret | ~400 | ~10 | New group, or a group missing the secret's label |
| D label batch (2,000 candidates, chunks of 100) | ~23,000 total | ~14,000 total | Once per new group, ever, for this list version |

Cost of a new group ≈ `23k × input_price + 14k × output_price` (prices per token). Most cost comes from new groups, and new groups fall over time as the cache fills. Watch three numbers weekly: new groups per day, cache hit rate on raw text, and USD per daily active player.

Guards: the daily budget cap, rate limits (`09-safety-and-anti-cheat.md`), a 120-character input limit, and pre-warming common openers.

## 5. Jobs
| Job | Trigger | What it does |
|---|---|---|
| Labeling worker | In-process queue; re-queues `partial` groups on startup | Step 6 in `03-engine.md` |
| Aggregate | `POST /v1/admin/jobs/aggregate` every 5 min (live) and hourly | Live crowd map for today, plus finalizing any closed day not yet final. Running hourly avoids daylight-saving bugs, because the endpoint decides what's due. |
| Puzzle status | Same endpoint | Sets `live` and `closed` on puzzles by date |
| Pre-warm, schedule, load | By hand (`pipeline/`) | `08-content-pipeline.md` |

GitHub Actions cron runs in UTC and can be delayed by a few minutes, which is fine for this.

## 6. Deployment
- **Web:** Vercel, deployed from `main`, with preview deployments per PR.
- **Engine:** one Docker container (`python:3.12-slim`) on a host that supports an always-on instance with about 1 GB RAM for the embedding model (D-014, choose at M2). Download the embedding model at build time so cold starts don't fetch it. Health check: `GET /healthz`.
- **Database:** Supabase, with a dev project and a prod project. Migrations come from `db/migrations/`.
- **Secrets:** set in each host's dashboard, never in the repo.

## 7. Local development
- Install Python 3.12, the Node LTS release and Git. On macOS, Homebrew covers all three. On Windows, use the python.org installer and Git for Windows.
- Engine on macOS / Linux: `python3.12 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements.txt`.
- Engine on Windows: `py -3.12 -m venv .venv`, then `.venv\Scripts\python -m pip install -r requirements.txt`.
- Either way, call the venv's Python directly (`.venv/bin/python -m …` or `.venv\Scripts\python -m …`), so there's no need to activate the venv or change PowerShell's execution policy.
- Web: `npm install`, then `npm run dev`. It points at `ENGINE_URL=http://localhost:8000`.
- Database: use the dev Supabase project. Never point local code at prod.
- The first run downloads the embedding model (~90 MB) to the Hugging Face cache.

## 8. Observability
- JSON logs with a request id carried from web to engine, plus `player_id` (never the secret).
- `GET /v1/admin/costs` and a simple `/admin` page later.
- Log the events the roadmap metrics need: session started, move answered, game finished, share clicked (from the web), crowd map viewed.
