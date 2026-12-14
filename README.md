# Twenty Bits (working title)

A daily 20 Questions game for the web.

- **Same secret for everyone, every day.** v1 uses one animal out of about 2,000.
- **Scored in bits.** Every yes/no question earns up to 1 bit for how evenly it splits what's still possible, so a smart question beats a lucky guess.
- **The crowd map.** When you finish, you see how everyone else hunted the same secret: the most common first questions, the paths, the sharpest question of the day, and how unusual your own path was.

Built by David Zhang and a friend (name TBD) over winter break 2026–27. **Status:** specs written, code not started. Launch target: week 1 of UCLA winter quarter (Jan 5–11, 2027).

## Start here
1. Read `docs/01-game-spec.md` (what the game is), then `docs/11-roadmap.md` (what we're building next).
2. Check `docs/13-decisions.md` for what's decided and what's still open.
3. Read `docs/12-team-workflow.md` before opening your first pull request. Nothing merges until the reviewer can explain the change.

## Docs
| # | Doc | What's in it |
|---|---|---|
| 01 | [Game spec](docs/01-game-spec.md) | Rules, screens, answers, share text, streaks |
| 02 | [Scoring](docs/02-scoring.md) | Bits math, efficiency, quality colors, test vectors |
| 03 | [Engine](docs/03-engine.md) | How a typed question becomes an answer and labels; prompts; caching |
| 04 | [Crowd map](docs/04-crowd-map.md) | What the end-of-game reveal shows and how it's computed |
| 05 | [Data model](docs/05-data-model.md) | Postgres tables |
| 06 | [API](docs/06-api.md) | Contract between the web app and the engine |
| 07 | [Architecture](docs/07-architecture.md) | Stack, env vars, jobs, deployment, cost |
| 08 | [Content pipeline](docs/08-content-pipeline.md) | Building the animal list, scheduling secrets |
| 09 | [Safety and anti-cheat](docs/09-safety-and-anti-cheat.md) | Threats and mitigations |
| 10 | [Testing](docs/10-testing.md) | Unit tests, evals, definition of done |
| 11 | [Roadmap](docs/11-roadmap.md) | Milestones M0–M3 and launch |
| 12 | [Team workflow](docs/12-team-workflow.md) | Roles, Git, pull requests, Git cheat sheet |
| 13 | [Decisions](docs/13-decisions.md) | Decision log and open questions |
| 14 | [Research](docs/14-research.md) | Psychology and market research behind the design |
| 15 | [Glossary](docs/15-glossary.md) | Terms used everywhere |

## Planned layout
```
engine/          Python 3.12 + FastAPI game server (sessions, scoring, LLM, labeling, aggregates)
web/             Next.js + TypeScript + Tailwind (UI, share card, crowd map views)
pipeline/        Scripts: candidate lists, pre-labeling, secret scheduling
db/migrations/   SQL migrations for Supabase Postgres
evals/           Offline eval sets for the LLM steps
docs/            Specs (start here)
```

## Local setup
You need Python 3.12, the Node LTS release and Git. The web commands are placeholders until the Next.js app is scaffolded.

macOS / Linux:
```bash
# Engine
cd engine
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q        # tests
.venv/bin/python -m ruff check .     # lint
.venv/bin/python -m ruff format .    # format

# Web (new terminal)
cd web
npm install
npm run dev
```

Windows (PowerShell): the same steps, but create the venv with `py -3.12 -m venv .venv` and call `.venv\Scripts\python` instead of `.venv/bin/python`.

Copy `engine/.env.example` to `engine/.env` and `web/.env.example` to `web/.env.local`, then fill in the values. Never commit those files.

## Team
| Area | Owner |
|---|---|
| Engine: scoring, question engine, LLM, labeling, pipeline | David |
| Web: UI, share card, crowd map views | Friend (TBD) |
| API contract, schema, decisions | Both |
