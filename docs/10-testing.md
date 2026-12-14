# 10 · Testing and evals

**Bottom line:** deterministic code (scoring, rules, share text) gets unit tests that run in seconds with no network. The LLM steps get small hand-graded eval sets run by hand, with results written down. Nothing is done until the checks pass.

## 1. Engine unit tests (`engine/tests/`, `python -m pytest -q`)
| File | Covers |
|---|---|
| `test_scoring.py` | Everything in `02-scoring.md` section 12 (the test vectors, state update, refunds, efficiency, quality thresholds, path rarity) |
| `test_masks.py` | Label string to `maskY`/`maskU`, negation swap, bytea round trip, inactive candidates removed from `ALL` |
| `test_game_rules.py` | Counted vs refunded, duplicates rejected, guess handling (right, wrong, already ruled out), the 20th move can be a guess, game-over rejections |
| `test_resolve.py` | The resolve pipeline with the fake LLM and fake embedder: cache hit skips the LLM; SAME reuses the group; OPPOSITE flips `negated`; DIFFERENT creates a group; identical canonical text skips the verifier |
| `test_labeling.py` | Chunking, skipping already-labeled `idx`, the secret's label isn't re-asked, missing ids retried once then set to `U`, status goes `partial` → `ready` |
| `test_api_contract.py` | Every endpoint's response validates against the pydantic models that mirror `06-api.md`; the secret's name never appears in any response before game over |
| `test_share.py` | Share text matches the examples in `01-game-spec.md` section 5 byte for byte |
| `test_budget.py` | The client refuses calls once the daily budget is spent and the API returns `unavailable` |

The fakes live in `engine/tests/fakes.py`. `FakeLLM` returns canned JSON keyed by prompt name and input. `FakeEmbedder` returns fixed vectors so that tests choose which pairs are neighbors.

## 2. Web tests (`web/`, `npm test` with Vitest)
- Share text and the quality-to-square mapping, against the same examples.
- Type guards for every API payload.
- The polling hook stops when nothing is pending and pauses when the tab is hidden.
- Later: one Playwright end-to-end test that plays a full game against a fake engine.

## 3. LLM evals (`evals/`, run by hand, cost-capped)
| Eval | Data | Target |
|---|---|---|
| Labeling | `evals/data/labeling_gold.csv`: 50 questions × 40 animals, hand-labeled `Y`/`N`/`U` by both of you | ≥ 95% agreement on gold `Y`/`N`; model `U` rate ≤ 10% |
| Grouping | `evals/data/grouping_pairs.csv`: 200 question pairs marked SAME, OPPOSITE or DIFFERENT, including tricky ones (bigger vs smaller, "live in water" vs "swim") | Precision for SAME and OPPOSITE ≥ 0.99 (false merges are the dangerous error); recall ≥ 0.80 |
| Classify | `evals/data/classify_cases.csv`: 150 inputs with the expected kind, invalid reason and guess name | ≥ 95% correct kind; 100% of off-topic "what's the answer" variants caught |

Run with `python -m evals.run <name> --limit N`. Each run appends a row to `evals/RESULTS.md` with the date, model, prompt version, score and cost. Rerun the relevant eval whenever a prompt version or model changes.

## 4. Definition of done (every PR)
1. The relevant tests pass locally (commands in `README.md`).
2. New logic has tests. Bug fixes come with a test that failed before the fix.
3. Docs are updated if behavior, the API, the schema or scoring changed.
4. The PR template is filled in, and the reviewer can explain the change (`12-team-workflow.md` section 3).
