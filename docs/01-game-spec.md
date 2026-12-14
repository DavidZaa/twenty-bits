# 01 · Game spec (v1)

**Bottom line:** every day, everyone hunts the same secret animal in up to 20 yes/no questions. Each question is scored by how smart it was, not how lucky it was. When you finish, you see how the whole crowd hunted it.

Status: draft for v1, with a launch target of the week of Jan 5, 2027. `D-xxx` numbers refer to `13-decisions.md`.

## 1. Daily loop
1. A new puzzle starts at 00:00 America/Los_Angeles (D-008). Puzzle number = days since `LAUNCH_DATE` + 1.
2. The home screen shows the puzzle number, the category (v1: Animals 🐾), how many possibilities there are today ("1,874 animals"), yesterday's secret and Question of the Day, and the player's streaks.
3. The player asks up to 20 counted questions, either typing them or guessing from an autocomplete list.
4. The game ends when the player guesses right (solved) or uses all 20 counted questions (failed).
5. The reveal screen shows the secret with one fun fact and a "Learn more" link, the player's stats, a Share button, and the live crowd map.
6. The next day's home screen shows highlights from yesterday's final crowd map.

## 2. Rules

### Answers
| Secret's label | Shown as | Effect on what's possible | Counts toward the 20? |
|---|---|---|---|
| `Y` | Yes | Rules out candidates labeled `N` | Yes |
| `N` | No | Rules out candidates labeled `Y` | Yes |
| `U` | Kind of | Rules out nothing | No for the first 3 per game (refunded), yes after that |

Candidates labeled `U` are never ruled out (D-004). The math is in `02-scoring.md`.

### Guesses
- A guess is a question that names one candidate. Players can tap Guess and pick from autocomplete, or type "Is it a zebra?".
- A right guess ends the game as solved. A wrong guess is answered No, counts, and rules out that candidate.
- If a player guesses a candidate their earlier answers already ruled out, it's answered No and counts, with the note "Your earlier answers ruled that out."

### Inputs that don't count
| Input | Example | Reply shown |
|---|---|---|
| Not a yes/no question | "What color is it?" | "Ask something with a yes or no answer." |
| Names something not in today's list | "Is it a unicorn?" | "That's not one of today's animals." |
| About the game, the AI or the answer | "What's the answer?" | "Nice try. Ask about the animal." |
| Offensive or spam | — | "Let's keep it clean." |
| Same meaning as an earlier question in this game | "Does it swim?" after "Can it swim?" | "You already asked that: Yes." |
| Over 120 characters | — | "Keep it under 120 characters." |
| Engine can't answer (provider down or daily budget spent) | — | "The oracle is napping. Try another question." |

### Other rules
- One game per player per puzzle. Progress is saved on the server and resumes on reload.
- The 20th counted question may be a guess.
- A repeated question gets the earlier answer in the new wording. After "Is it a mammal?" → Yes, asking "Is it not a mammal?" gets "You already asked that: No."
- Guessing the same animal twice is a duplicate too, so it doesn't count again.
- Players can flag any answer as wrong. Flags never change the current game (see `03-engine.md`, Disputes).

## 3. Screens (mobile first, 375 px wide)

### Home
- Title, puzzle number, category chip, possibilities count, and a Play or Continue button.
- Yesterday card: the secret, the Question of the Day (canonical text, its bits, its credit), and a link to yesterday's crowd map.
- Streaks: play streak, win streak, and whether a freeze is available.

### Play
- Header: `#12 · Animals 🐾 · 14 left · ~440 possible`.
- Move list, newest at the bottom. Each move shows the player's own text, a small "Read as: Does it live in water?" line when the canonical text differs, an answer chip (Yes / No / Kind of), and a quality square once it's scored. Until then a shimmer placeholder sits in the square's spot.
- Text input with Send. The Guess button opens autocomplete (names only, after 2 or more letters).
- "Kind of refunds: 2 left".
- The answer appears right away (target under 1.5 s). The score and possibilities count can land a few seconds later. Never block the next question on scoring.
- Each answer has a small "That's wrong" flag action.

### Reveal
- The secret's name and category emoji, a fun fact, and a "Learn more" link to Wikipedia.
- Stats: "Solved in 11/20" or "X/20", efficiency %, and the possibilities path "1,874 → 440 → 190 → … → 1".
- The Share button (section 5), with the crowd map below it (`04-crowd-map.md`).
- If any move is still being scored, show "Finalizing your score…" until all are done.

### How to play (modal on first visit)
"Ask yes/no questions. Great questions split what's left in half. Guess when you know." Add one example game with three moves.

### About and Privacy
What we store: a random player id, your questions and answers, and an optional nickname. No accounts and no ads in v1.

## 4. Scoring shown to players
- Each move gets a quality square: 🟩 at 0.90 bits or more, 🟨 from 0.50 to 0.89, 🟥 under 0.50, ⬜ for a refunded Kind of, ⬛ for a wrong guess, and 🎯 for the right guess.
- Headline: efficiency %, the average expected bits of counted moves, leaving out the winning guess. Math in `02-scoring.md` (D-003).
- Possibilities left are shown after each answer. Whether to show them during play is an open question; the proposal is yes.

## 5. Share text (exact format)
Solved:
```
Twenty Bits #12 🐾
Solved in 11/20 · 88% efficient
🟩🟩🟨🟩🟩🟥🟩🟩🟨🟩🎯
Rarer path than 87% of players
twentybits.example
```
Failed (20 counted moves plus 1 refunded Kind of, so 21 squares):
```
Twenty Bits #12 🐾
X/20 · 74% efficient · 3 left
🟩🟨🟥🟩⬜🟩🟨🟩🟩🟥🟩🟨🟩⬛🟩🟩🟨🟩🟨⬛⬛
twentybits.example
```
Rules:
- Line 1 is the name, puzzle number and category emoji. Line 2 is the result. Line 3 has one square per move in order, refunded moves included. Line 4 appears only when a rarity percentile exists (at least 50 finished players). The last line is the site URL, a placeholder until D-010 is decided.
- Never include the secret, any question text, or Yes/No answers (D-012).
- A solve on the very first move reads `Solved in 1/20 · Lucky first guess!`.
- On mobile, use the Web Share API. Otherwise copy to the clipboard and show a "Copied" toast.

## 6. Streaks
- Play streak counts consecutive puzzle days with a finished game. Win streak counts consecutive solved games.
- One automatic freeze per 7 days protects the play streak for a single missed day. No paid repairs and no guilt messages. v1 sends no notifications at all.
- Streaks are stored on the player row on the server. The browser only caches them for display.

## 7. Players and privacy
- There is no login (D-009). The first visit creates a random player id (UUID), stored in an httpOnly cookie set by the web server and mirrored in localStorage.
- Players can set an optional nickname (3–16 characters, moderated) and opt in to being credited for Question of the Day.
- Clearing cookies starts a new player. That's accepted for v1.

## 8. Not in v1
Animal images, other categories, friend pods, tap-to-ask suggestions, specials (Liar Friday, Devil Sunday), notifications, accounts, ads, native apps. The parked ideas are listed in `14-research.md`.

## 9. What success looks like in the first month
These are starting targets, to be revised after week 1.
- Day-1 return of at least 30% and day-7 return of at least 15% of new players.
- At least 20% of finished games get shared.
- Median time to finish is 5 minutes or less.
- Fewer than 1% of answered moves get flagged.
- LLM cost per daily active player is reviewed weekly on the cost page.
