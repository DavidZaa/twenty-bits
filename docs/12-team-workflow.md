# 12 · Team workflow

**Bottom line:** each of you owns one half, you meet at the API contract, every change goes through a small pull request that the other person reviews, and nothing merges until the reviewer can explain it.

## 1. Roles
| Area | Owner | Main files |
|---|---|---|
| Engine: scoring, rules, question engine, LLM, labeling, aggregates | David | `engine/`, `evals/` |
| Content pipeline | David (the friend runs `schedule.py` in months David wants to play blind) | `pipeline/` |
| Web: UI, share text, crowd map views, autocomplete | Friend | `web/` |
| API contract, schema, decisions | Both | `docs/06-api.md`, `docs/05-data-model.md`, `docs/13-decisions.md` |

If the friend would rather do backend work, swap the halves. The contract stays the same.

## 2. Working in parallel
- Agree on `06-api.md` first. The web side builds against a fake engine (canned JSON from the contract). The engine side tests with pydantic models of the same contract.
- Any change to the contract is its own small PR that you both approve before either side builds on it.

## 3. Branches, commits, pull requests
- `main` is protected: changes come only through PRs, each with 1 approving review.
- Branch names: `engine/scoring-vectors`, `web/play-screen`, `docs/decisions-d001`.
- Commit prefixes: `feat:`, `fix:`, `test:`, `docs:`, `chore:`, `refactor:`.
- Keep PRs under ~400 changed lines when you can. Fill in the template in `.github/pull_request_template.md`.
- Before approving, the reviewer walks through the change with the author until they can explain what it does, why, and how it handles the edge cases.
- Merge with "Squash and merge" so `main` reads like a list of finished changes.

## 4. Weekly rhythm
- **Sunday, 15 minutes:** pick next week's tasks from `11-roadmap.md` and record any decisions in `13-decisions.md`.
- **Two build sessions a week, about 2 hours each:** pair on the hardest part, split the rest.
- **Between sessions:** solo tasks and reviewing each other's PRs within a day.
- Track tasks as GitHub issues labeled `engine`, `web`, `docs` or `content`, with milestones M0–M3.

## 5. Git cheat sheet
These commands are the same in any shell (zsh, bash or PowerShell).
```bash
# One-time setup
git clone https://github.com/<owner>/<repo>.git
cd <repo>

# Start a task
git switch main
git pull
git switch -c engine/scoring-vectors

# Save work
git status
git add engine/core/scoring.py engine/tests/test_scoring.py
git commit -m "feat: expected bits with test vectors"
git push -u origin engine/scoring-vectors     # first push of this branch

# Open a PR (GitHub CLI)
gh pr create --fill
gh pr view --web

# Main moved on while you were working
git switch main
git pull
git switch engine/scoring-vectors
git merge main          # fix any conflicts, then:
git add <fixed files>
git commit
git push

# Review your partner's PR locally
gh pr checkout <number>
```
Conflicts look like `<<<<<<<`, `=======` and `>>>>>>>` blocks. Keep the right lines, delete the markers, then `git add` and `git commit`. When in doubt, ask in the PR before forcing anything. Never use `git push --force` on `main`.
