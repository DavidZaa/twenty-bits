# 04 · Crowd map

**Bottom line:** after you finish, you see how everyone hunted the same secret: the most common first questions, the main paths, the sharpest question of the day, and how unusual your own path was. It's Krillion's rarity idea applied to questions instead of answers (D-011).

## 1. When it's visible
- Only to players who finished today's game. The server enforces this and returns 403 otherwise, so there are no spoilers.
- During the day it's **live**, recomputed at most every 5 minutes and cached.
- The **final** snapshot is taken after the day closes (at 00:05 America/Los_Angeles or the next scheduler run). The next day's home screen shows yesterday's final highlights.
- Yesterday's and older crowd maps are public, because the secret is already revealed.

## 2. What it shows (v1)
1. **Headline stats:** players finished, solve rate, median questions to solve, median efficiency.
2. **Top openers:** the 5 most common first-question groups, each with its canonical text, the % of finished players who opened with it, and its `E` from the full list. Only groups with at least 3 distinct askers appear.
3. **Question of the Day (sharpest opener):** among first-question groups that passed moderation, the one with the highest `E` from the full list. Ties go to the group with fewer askers (rarer), then the earlier first ask. Credit goes to the first asker's nickname if they opted in, otherwise "a player". This is exempt from the 3-asker rule because its text is canonical and moderated.
4. **Path tree:** the first 3 moves as a tree. A branch shows if at least 1% of finished players and at least 3 players took it. The viewer's own path is always drawn and highlighted, even if they're the only one on it (only they see it).
5. **Your rarity:** the percentile from `02-scoring.md` section 10, shown once 50 or more players have finished.
6. **Only you asked:** the viewer's counted questions that no one else asked, in canonical form. Only the viewer sees these.

Later (v1.1 ideas): most common wrong guess, the question that cut the most possibilities on average, and "players like you also asked".

## 3. Data rules
- Show canonical text only, which the LLM writes in neutral wording. Never show another player's raw text.
- A group's text is displayed only when `question_groups.moderation = 'approved'`. Groups are auto-approved when the classifier found them clean and they pass the wordlist. Anything else stays pending until a person reviews it.
- Exclude `too_lucky` sessions and rate-limited abusers from every statistic.
- Count refunded Kind of moves for paths, but not for efficiency.

## 4. How it's computed
Inputs: finished sessions for the puzzle, plus their moves in order.

```
players      = finished sessions, minus excluded ones
openers      = count of distinct sessions per (group, negated) at move_no of the first counted move
tree         = trie over the first 3 moves' (group or guess candidate, negated) keys; node.count = sessions
p_g          = distinct sessions that asked group g at any point / players
rarity       = per-session mean surprisal, then the percentile rank (02-scoring.md §10)
qotd         = argmax over openers of E_full(g), tie-break by fewer askers, then earliest created_at
```
- Answers along a path follow from the secret, so the path key doesn't need them. The tree can still show the answer chip per edge.
- Cost is O(moves). Plain Python dicts handle a day with ~1M moves. If that gets slow, move to SQL `GROUP BY`.
- Store the output JSON in `daily_aggregates (puzzle_id, kind)` with kind `live` or `final`.
- The JSON shape is in `06-api.md` under `GET /api/crowd-map`.

## 5. Small-crowd behavior (important at launch)
| Finished players | Shown |
|---|---|
| Under 10 | Headline stats plus "Too early for the crowd map. Check back later." Your own path is still shown. |
| 10–49 | Stats, top openers, Question of the Day, tree. No rarity percentile. |
| 50 or more | Everything |

## 6. UI notes (web)
- Mobile order: headline stats, then the Question of the Day card, top openers, your rarity badge, the tree (horizontal scroll), and Only you asked.
- Reuse the quality-square colors for `E`.
- The tree can be a simple indented list in v1, upgraded to an icicle or Sankey chart later. Don't block launch on the fancy version.
