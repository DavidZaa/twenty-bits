# 02 · Scoring

**Bottom line:** each question earns *expected bits*, a measure of how evenly it splits the candidates still possible. A perfect 50/50 split is worth 1 bit. The headline score is *efficiency*: the average bits per counted question, shown as a percent. Luck changes how many candidates are left, not your score. (D-003 and D-004 are Proposed.)

## 1. Definitions
- **Candidate list** `C`: today's possible secrets, with `N0 = |C|` (v1: all active animals).
- **State** `S`: candidates still possible for this player. It starts as `C`.
- **Label** `L_g(c) ∈ {Y, N, U}`: the engine's answer to question group `g` for candidate `c` (see `03-engine.md`).
- For a move with group `g` at state `S`:
  - `y` = number of candidates in `S` labeled `Y`
  - `m` = number labeled `N`
  - `u` = number labeled `U`
  - `n = y + m + u = |S|`
- **Displayed answer** = `L_g(secret)`: `Y` shows Yes, `N` shows No, `U` shows Kind of.

## 2. State update (conservative rule, D-004)
| Answer | New state `S'` |
|---|---|
| Yes | `{c ∈ S : L_g(c) ∈ {Y, U}}` |
| No | `{c ∈ S : L_g(c) ∈ {N, U}}` |
| Kind of | `S` (nothing ruled out) |

Why conservative: labels can be wrong exactly where things are ambiguous, so we never rule out a candidate based on an uncertain label. The cost is that `S` may keep a few candidates that are strictly impossible (if the secret were labeled `U`, the answer would have been Kind of). That's acceptable for v1.

Rejected alternative (strict rule): rule out `U` candidates on Yes and No. It's sharper, but it punishes players for our labeling noise.

Refunds: the first 3 Kind of answers in a game are refunded and don't count toward the 20. Later Kind of answers count, and their state still doesn't change.

## 3. Expected bits (the skill score for a move)
```
E = (y/n) · log2( n / (y + u) )  +  (m/n) · log2( n / (m + u) )
```
- A term with a zero count is 0. If `y = m = 0`, then `E = 0`.
- With `u = 0`, `E` is the binary entropy `H(y/n)`, between 0 and 1, and maxes out at 1 for a 50/50 split.
- Ambiguity (`u > 0`) always lowers `E`. Vague questions are weak questions.
- `E` describes the question at the moment it's asked, before the answer. A Kind of answer doesn't change it.
- Guesses use the same formula, with `y = 1` if the guessed candidate is in `S` and `y = 0` otherwise, and `u = 0`.

Why expected bits and not realized bits: realized bits reward luck. Asking "Is it a cat?" and getting Yes realizes about 11 bits on a 2,000-animal list, but it was a terrible question. `E` rewards the decision, which is what players can control.

## 4. Realized bits (shown as possibilities left)
```
R = log2( n / |S'| )
```
The total over a game is `log2(N0 / |S_final|)`. Players see this as counts ("1,874 → 440 → 190"), not as bits.

## 5. Efficiency (the headline)
```
efficiency = round( 100 × mean(E over counted moves, excluding the final correct guess) )
```
- `round` means round half up (12.5 → 13), not the round-half-to-even that Python's `round()` does.
- Refunded Kind of moves are excluded.
- Wrong guesses are included, so guessing early is costly.
- If the game is solved on the first counted move, there are no moves to average. Refunded Kind of answers before it don't change that, since they rule nothing out. Efficiency is `null` and the share line says "Lucky first guess!". The session gets the `too_lucky` flag (see `09-safety-and-anti-cheat.md`).
- Failed games average all 20 counted moves.

## 6. Quality squares
| Square | Condition |
|---|---|
| 🟩 | `E ≥ 0.90` |
| 🟨 | `0.50 ≤ E < 0.90` |
| 🟥 | `E < 0.50` |
| ⬜ | refunded Kind of |
| ⬛ | wrong guess (whatever its `E`) |
| 🎯 | correct guess |

A counted Kind of (the 4th or later) is colored by its `E`.

## 7. Benchmarks
| `N0` | `log2(N0)` | Questions a perfect player needs to isolate it |
|---|---|---|
| 1,000 | 9.9658 | 10 |
| 1,874 | 10.8719 | 11 |
| 2,000 | 10.9658 | 11 |
| 2,048 | 11.0000 | 11 |
| 3,000 | 11.5507 | 12 |

After isolating the secret, a perfect player still needs the guess, unless their last question was itself a 50/50 guess. With 2,000 animals, expect about 11–12 questions for perfect play. Twenty questions leaves room for mistakes, which is the point.

## 8. Test vectors (unit tests must match to 4 decimals, absolute tolerance 1e-4)
| # | Case | n | y | m (no) | u | Expected bits E | Left if Yes | Realized if Yes | Left if No | Realized if No |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Perfect split | 2000 | 1000 | 1000 | 0 | 1.0000 | 1000 | 1.0000 | 1000 | 1.0000 |
| 2 | Good split with ambiguity | 2000 | 900 | 1000 | 100 | 0.8812 | 1000 | 1.0000 | 1100 | 0.8625 |
| 3 | Lopsided | 2000 | 40 | 1960 | 0 | 0.1414 | 40 | 5.6439 | 1960 | 0.0291 |
| 4 | Guess from the full list | 2000 | 1 | 1999 | 0 | 0.0062 | 1 | 10.9658 | 1999 | 0.0007 |
| 5 | Guess between two | 2 | 1 | 1 | 0 | 1.0000 | 1 | 1.0000 | 1 | 1.0000 |
| 6 | One in four | 4 | 1 | 3 | 0 | 0.8113 | 1 | 2.0000 | 3 | 0.4150 |
| 7 | Useless (everything Yes) | 500 | 500 | 0 | 0 | 0.0000 | 500 | 0.0000 | — | — |
| 8 | All ambiguous (answer must be Kind of) | 300 | 0 | 0 | 300 | 0.0000 | — | — | — | — |
| 9 | Heavy ambiguity | 1000 | 300 | 300 | 400 | 0.3087 | 700 | 0.5146 | 700 | 0.5146 |

These numbers were computed with the formulas above in float64.

## 9. Worked game
| Move | Question | n | y | m | u | E | Answer | Left after | Realized |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Is it a mammal? | 2000 | 420 | 1560 | 20 | 0.7240 | Yes | 440 | 2.1844 |
| 2 | Does it live in Asia? | 440 | 150 | 250 | 40 | 0.7547 | Yes | 190 | 1.2115 |
| 3 | Is it bigger than a dog? | 190 | 70 | 100 | 20 | 0.7461 | No | 120 | 0.6630 |
| 4 | Is it a giant panda? (wrong guess) | 120 | 1 | 119 | 0 | 0.0695 | No | 119 | 0.0121 |

Efficiency after 4 moves = mean(0.7240, 0.7547, 0.7461, 0.0695) = 0.5736, or **57%**. Squares: 🟨🟨🟨⬛. The early guess cost a lot. Without it, the player was at 74%.

## 10. Path rarity (used by the crowd map; defined here so all the math lives in one place)
For a player `P` on a given day, take each counted, non-guess move with group `g`:
- `p_g` = (finished players who asked `g` at any point) ÷ (finished players)
- surprisal `s_g = −log2(p_g)`
- `R_P` = mean of `s_g` over the player's moves
- **Rarity percentile** = the share of finished players whose `R` is lower than `R_P`, rounded down to a whole percent.

Example: a player's three questions were asked by 62%, 8% and 0.4% of players. Their surprisals are 0.6897, 3.6439 and 7.9658, so `R = 4.0998`.

Compute rarity only when at least 50 players have finished. Exclude `too_lucky` sessions from the population.

## 11. Implementation notes
- Represent sets as bitmasks over candidate `idx`, using a Python `int`. For each group, precompute `maskY` and `maskU` from its label string. Then `maskN = ALL & ~maskY & ~maskU`.
- Per move: `y = (S & maskY).bit_count()`, `u = (S & maskU).bit_count()`, `m = n − y − u`. That's microseconds for a few thousand candidates.
- For a negated question, swap `maskY` and `maskN`. `U` stays `U`.
- Guess masks are built directly: `maskY = 1 << idx`, `maskU = 0`. No LLM involved.
- Compute in float64. Round only for display.
- Score each move once, store `expected_bits`, `n_before` and `n_after` on the move row, and never rescore it with newer labels.
- Scoring is sequential: move k+1's `S` depends on move k's labels. While labels are pending, keep accepting questions (the secret's answer doesn't need `S`), and score the queue in order once labels arrive.

## 12. Unit tests to write (`engine/tests/test_scoring.py`)
1. `expected_bits` matches vectors 1–9.
2. `apply_answer`: Yes keeps `Y ∪ U`, No keeps `N ∪ U`, Kind of keeps everything.
3. Refunds: the first 3 Kind of answers aren't counted, the 4th is.
4. Efficiency: the worked game gives 57. A first-move solve gives `None`. Refunded moves and the final correct guess are excluded.
5. Quality thresholds: 0.90 is green, 0.8999 yellow, 0.50 yellow, 0.4999 red. Wrong guesses are black and correct guesses are the target.
6. Game over: after 20 counted moves the next ask is rejected. After a solve the next ask is rejected.
7. Negation flips `Y` and `N` and leaves `U`.
8. Path rarity example gives 4.0998.
