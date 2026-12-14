# 08 · Content pipeline

**Bottom line:** v1 needs one good list of about 2,000 animals with permanent positions, popularity scores and links. About 600 of the best-known ones can be daily secrets. Secrets are scheduled 30 days ahead without the scheduler seeing them.

## 1. The Animals list (v1, D-001 Proposed)
Inclusion rules:
- Animals a curious 12-year-old might know or recognize once told: "lion", "bald eagle", "great white shark", "axolotl", "house cat".
- One entry per everyday concept. No dog or cat breeds except "dog" and "cat" themselves; breeds can come in a later category. Species-level common names where people use them ("emperor penguin"), and group names where people do ("jellyfish").
- Famous extinct animals are allowed (about 30 at most: dodo, woolly mammoth, T. rex), tagged `extinct`.
- No mythical creatures, no fictional characters, no humans.
- Target size: 1,500–2,500 active candidates. `secret_eligible` goes to the top ~600 by popularity, with a mix across classes.

Fields per candidate: `name`, `aliases` (e.g. "orca" ↔ "killer whale"), `wiki_url`, `popularity`, `tags` (class such as mammal, bird, fish, reptile, amphibian, insect or other invertebrate, plus `extinct` and `domestic`), and `fun_fact` for secret-eligible ones.

## 2. Sources and licenses
- **Wikidata** (CC0): candidate discovery, English labels, aliases and Wikipedia links.
- **Wikipedia pageviews** (Wikimedia REST API): popularity, from the last 365 days of views on the English article.
- **Wikipedia text** (CC BY-SA): **don't copy it.** Write fun facts in our own words and link to the article.
- **LLM help:** suggesting aliases, flagging duplicates and drafting fun facts. A person checks every fun fact before it can be used.

## 3. Scripts (`pipeline/`, idempotent, all with `--dry-run`)
| Order | Script | Output |
|---|---|---|
| 1 | `build_animals.py` | `pipeline/out/animals_v1.csv` (name, aliases, wiki_url, tags) |
| 2 | `dedupe_review.py` | Suspicious pairs (same Wikipedia page, overlapping aliases, near-identical names) for a person to resolve |
| 3 | `popularity.py` | Adds a `popularity` percentile from pageviews |
| 4 | `load_candidates.py` | Upserts into `candidates`. New rows get the next `idx`, and existing `idx` values never change. Bumps `categories.list_version` when rows are added. |
| 5 | `prewarm.py` | Labels every question in `pipeline/data/openers_animals.txt` through the real engine path |
| 6 | `label_audit.py` | Samples 200 random (group, candidate) labels into a CSV for both of you to grade. Reports agreement. |
| 7 | `fun_facts.py` | Drafts fun facts for secret-eligible animals into a CSV for review. Only approved facts get loaded. |
| 8 | `schedule.py --days 30 [--blind]` | Picks secrets and writes `puzzles` rows |

## 4. Quality bars before launch
- Label audit agreement of at least 95% on items you two marked `Y` or `N`, and a `U` rate of at most 10%. Record results in `evals/RESULTS.md`.
- No duplicate concepts in the list, and every alias resolves to exactly one candidate.
- Every secret-eligible animal has a `wiki_url` and an approved fun fact.

## 5. Scheduling secrets
Rules for `schedule.py`:
- Pick only from `secret_eligible` and `active` candidates.
- No repeats within 180 days.
- Never 2 days in a row from the same class (no back-to-back mammals). Mix difficulty by popularity tier: 4 easy, 2 medium and 1 hard per week.
- Write `puzzles` rows for the next N days that don't have one yet. Never overwrite an existing row.

**Playing blind:** whoever runs the scheduler could see the answers. `--blind` validates and writes without printing any names, only counts and checks. Use `--blind` by default. Only print names when fixing a specific problem, and then let the other person run the scheduler for that month.

## 6. Later categories (v1.1, if D-001 becomes rotation)
Foods, everyday objects, places (countries and cities), fictional characters, sports. Each one needs its own list, openers file, label audit and fun facts before it can go live. For any category with real people, add the sensitive-question rules in `09-safety-and-anti-cheat.md` first.
