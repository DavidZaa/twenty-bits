# 11 · Roadmap

**Bottom line:** a playable terminal version by Dec 20, a playable web version by Dec 27, the crowd map and a playtest by Jan 3, and a soft launch at UCLA in week 1 of winter quarter. Scope is cut to fit about two 2-hour sessions together per week plus solo time, during a break that also includes interview prep and the GRE.

## M0 · Kickoff (Dec 14–17)
- The friend confirms and picks a half (web by default, see `12-team-workflow.md`).
- Create a private GitHub repo with this content, protect `main`, and add both people.
- Create accounts: a Supabase dev project, an Anthropic API key **with a monthly spend limit set in the console**, and Vercel.
- Decide D-001 (category scope), D-005 (stack) and the monthly budget. Name ideas for D-010 can wait.
- **Done when:** both of you can clone the repo, run `python -m pytest -q` (even with zero tests) and `npm run dev`.

## M1 · Terminal prototype (by Sun Dec 20)
- Engine: `core/scoring.py` with every test vector passing, `core/masks.py`, and `core/game.py` rules.
- `llm/` client with schema validation, cost logging and the budget guard. Prompts `classify_v1` and `label_v1`.
- A 300-animal starter list (a CSV is fine, no database yet).
- `python -m engine.cli play --secret "red panda"`: ask in the terminal, get answers and live bits.
- Web (in parallel): scaffold Next.js, then build the Play screen against a fake engine that returns canned responses from `06-api.md`.
- **Done when:** you two play 3 full games in the terminal and the scores match hand math for at least one game.

## M2 · Playable web v0 (by Sun Dec 27)
- Migrations `0001_init.sql` and `0002`, then load the full animal list (1,500–2,500) with `pipeline/load_candidates.py`.
- Engine API: `today`, `game/start`, `ask`, `guess`, `scores`, `result`, `candidates`. Sessions are stored in Postgres, and puzzles are picked by date.
- Background labeling worker plus sequential scoring.
- Web: Home, Play, Reveal, the share button, and the How to play modal, wired to the real engine.
- Deploy to preview URLs and choose the engine host (D-014).
- **Done when:** 5 friends finish a game on their phones with no help.

## M3 · Crowd map and polish (by Sun Jan 3)
- Grouping: embeddings, the verifier and the raw-text cache. Run `prewarm.py` on the openers.
- Crowd map v0: headline stats, top openers, Question of the Day and your rarity. The tree can be a plain indented list.
- Flags plus the admin relabel endpoint. Streaks. The cost endpoint.
- Run the three evals once and the label audit. Fix the worst prompt problems.
- Schedule 30 days of secrets with `--blind`.
- **Done when:** a 10-person playtest over 3 days has at least 5 of 10 people come back the next day, and no flagged answer stays unreviewed for more than 24 hours.

## Launch · UCLA soft launch (week 1 of winter quarter, around Jan 4–10, 2027)
- Channels: your own group chats, r/ucla, and CS and linguistics clubs. Post the share grid, never a link alone.
- Every day: check cost, flags and the crowd map; fix forward.
- Set `LAUNCH_DATE` so that puzzle #1 is launch day.

## Cut lines if you fall behind (in this order)
1. Drop the path tree and keep top openers plus Question of the Day.
2. Drop streak freezes and keep plain streaks.
3. Drop nickname credit and show "a player".
4. Drop the verifier and only reuse groups on exact canonical text. That's more expensive, but always correct.
5. Launch with a 1,000-animal list.

## Calendar notes
- Dec 24–25 and Dec 31–Jan 1 are light days. Don't plan sessions then.
- Keep the week before David's GRE (date TBD, early January) light for him. The friend can carry web polish that week.

## v1.1 backlog (after launch; pick by what the data says)
- Rotating daily categories (if D-001 goes that way).
- Tap-to-ask suggestions from the crowd's most-asked questions at the same point.
- Friend pods and weekend secrets set by friends (Dixit-style scoring: the setter scores only if some, but not all, friends crack it).
- Specials: Liar Friday (the AI lies exactly once) and Devil Sunday (no fixed secret; the AI dodges until cornered).
- Stump the AI (reverse mode).
- A headline secret drawn from today's news.
- Image share cards, an installable app (PWA), and accounts to sync streaks across devices.
