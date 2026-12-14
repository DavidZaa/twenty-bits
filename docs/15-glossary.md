# 15 · Glossary

| Term | Meaning |
|---|---|
| **Candidate** | One possible secret, such as "red panda". It belongs to a category and has a permanent `idx`. |
| **Candidate list** (`C`, size `N0`) | Every active candidate for today's puzzle |
| **`idx`** | A candidate's permanent position, used in label strings and bitmasks. Never reused or reordered. |
| **Secret** | Today's candidate. Only the server knows it until a player's game ends. |
| **Secret-eligible** | A candidate well-known enough to be a secret (about the top 600 by popularity) |
| **Raw text** | Exactly what the player typed |
| **Canonical text** | The LLM's neutral rewrite of a question ("Does it live in water?"). The only question text ever shown to other players. |
| **Negated** | Flag for a question asked in the opposite direction ("Isn't it a mammal?"). Its answer swaps `Y` and `N`. |
| **Question group** (`g`) | All phrasings with the same meaning in a category. Labels are stored per group. |
| **Verifier** | The LLM call that decides whether two questions are SAME, OPPOSITE or DIFFERENT |
| **Label** | `Y`, `N` or `U` for one (group, candidate). `?` means not labeled yet. |
| **Label string** | One character per `idx`, holding a group's labels for every candidate |
| **Kind of** | The displayed answer when the secret's label is `U`. It rules out nothing and is refunded up to 3 times per game. |
| **Refund** | A Kind of answer that doesn't count toward the 20 questions |
| **State** (`S`) | The candidates still possible for one player, stored as a bitmask |
| **Expected bits** (`E`) | How evenly a question splits `S`, from 0 to 1 bit. The skill score for a move. |
| **Realized bits** (`R`) | How much the actual answer narrowed `S`. Depends on luck. Shown as possibilities left. |
| **Efficiency** | The average `E` over counted moves (leaving out the winning guess), as a percent. The headline score. |
| **Quality square** | 🟩🟨🟥⬜⬛🎯, one per move in the share grid |
| **Path** | The sequence of question groups a player asked |
| **Rarity percentile** | How unusual a player's path was compared with everyone who finished that day |
| **Crowd map** | The post-game view of how everyone hunted the same secret |
| **Question of the Day** | The highest-`E` first question asked by anyone that day |
| **Opener** | A player's first counted question |
| **Pre-warming** | Labeling common openers before launch so they cost nothing at play time |
| **Too lucky** | A session solved on the first move. Excluded from crowd stats. |
| **Dispute / flag** | A player marking an answer as wrong. Three flags on the same (group, secret) trigger a review. |
| **List version** | Bumped whenever candidates are added to a category. Labels are stored per list version. |
| **Prompt version** | Which prompt file produced a label set or classification, such as `label_v1` |
