# 13 · Decisions

**How to use this:** each decision gets a row. Never delete a row. To change a decision, add a new row that supersedes the old one and mark the old one `Superseded by D-xxx`. Status is one of: **Accepted** (both agreed), **Proposed** (the default we build to, not yet agreed), **Open** (not decided).

| ID | Decision | Status | Date | Notes |
|---|---|---|---|---|
| D-000 | The game is a daily 20 Questions where everyone hunts the same secret | Accepted (David) | 2026-12-13 | Friend to confirm at M0 |
| D-000b | The two core twists are bits scoring and the crowd map | Accepted (David) | 2026-12-13 | Chosen from a list of 8 twists; the others are parked in `14-research.md` |
| D-001 | v1 has one category, Animals (~2,000 candidates, ~600 secret-eligible). Rotating daily categories come after launch. | Proposed | 2026-12-13 | Alternatives considered: one big "everyday things" list (more arguments over answers), famous people only (touchier questions). The original plan was rotating categories; v1 narrows that to one for scope. |
| D-002 | Players type questions. Guesses come from autocomplete or typed "Is it a…?". Tap-to-ask suggestions are v1.1. | Proposed | 2026-12-13 | |
| D-003 | Each move is scored by expected bits (split quality), not realized bits. The headline is efficiency %. | Proposed | 2026-12-13 | Scoring luck would make "Is it a cat?" → Yes the best move |
| D-004 | Three answers: Yes / No / Kind of. Kind of rules out nothing and is refunded up to 3 times per game. `U` candidates are never ruled out. | Proposed | 2026-12-13 | The strict alternative is in `02-scoring.md` section 2 |
| D-005 | Stack: Python 3.12 + FastAPI engine as the game server, Next.js + TypeScript web, Supabase Postgres. The browser talks only to web `/api/*`. | Proposed | 2026-12-13 | Swap the halves if the friend prefers backend |
| D-006 | Embeddings run inside the engine (all-MiniLM-L6-v2) with brute-force cosine search. No pgvector in v1. | Proposed | 2026-12-13 | |
| D-007 | LLM: Anthropic API, a fast model for classify, verify and label, and a strong model for disputes only, behind a provider interface | Proposed | 2026-12-13 | Check current model ids and prices before M1 |
| D-008 | The puzzle day starts at 00:00 America/Los_Angeles | Proposed | 2026-12-13 | Launch audience is UCLA |
| D-009 | No login in v1: a random player id in an httpOnly cookie, plus an optional nickname | Proposed | 2026-12-13 | |
| D-010 | Working title "Twenty Bits". The final name and domain are open. | Open | 2026-12-13 | |
| D-011 | The crowd map is visible only after finishing. It's live during the day and final at reset. Question of the Day = the sharpest opener. | Proposed | 2026-12-13 | |
| D-012 | The share grid shows question-quality colors and never Yes/No answers or text | Proposed | 2026-12-13 | |
| D-013 | Merge rule: the reviewer must be able to explain the change before approving | Proposed | 2026-12-13 | |
| D-014 | Engine host: choose at M2. It needs an always-on instance with ~1 GB RAM. | Open | 2026-12-13 | |
| D-015 | Labels are stored as one string per (group, list version, prompt version), aligned to `idx`. Stored move scores are never recomputed. | Proposed | 2026-12-13 | |

## Open questions
1. The friend's name, skills and preferred half.
2. The monthly API budget, which sets `DAILY_LLM_BUDGET_USD` and the provider spend limit.
3. The name and domain (D-010).
4. The engine host (D-014).
5. The launch date and channels. The target is week 1 of winter quarter.
6. Whether to show the exact possibilities-left count during play, or only on the reveal. The proposal is to show it, since it teaches good questioning. Revisit if it makes the game too easy.
