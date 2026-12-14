# 05 · Data model (Supabase Postgres)

**Bottom line:** candidates have permanent `idx` positions. Question labels are stored as one character per `idx`. Each player's remaining possibilities are a bitmask over `idx`. Every write goes through the engine's server connection. Row Level Security is on with no public policies.

## 1. Encodings
- **Label string:** a `text` with one character per candidate `idx` (`0..max_idx`): `Y`, `N`, `U`, or `?` (not labeled yet). Example for 6 candidates: `YNN?UY`.
- **State mask:** a `bytea` bitset over `idx`, little-endian. In Python: `mask.to_bytes((max_idx + 8) // 8, "little")` and `int.from_bytes(b, "little")`.
- **Inactive candidates:** stay in the label strings, but are cleared from `ALL` (the starting mask) and from candidate lists.

## 2. Tables

```sql
create table categories (
  id            smallint primary key,
  slug          text unique not null,          -- 'animals'
  name_singular text not null,                 -- 'animal'
  name_plural   text not null,                 -- 'animals'
  emoji         text not null,                 -- '🐾'
  list_version  int not null default 1,        -- bump when candidates are added
  created_at    timestamptz not null default now()
);

create table candidates (
  id              bigint generated always as identity primary key,
  category_id     smallint not null references categories(id),
  idx             int not null,                -- permanent position in label strings and masks
  name            text not null,
  aliases         text[] not null default '{}',
  popularity      real not null default 0,     -- 0..1 percentile from Wikipedia pageviews
  secret_eligible boolean not null default false,
  tags            text[] not null default '{}',-- e.g. {mammal, extinct}
  wiki_url        text,
  fun_fact        text,                        -- original wording, human-checked
  active          boolean not null default true,
  created_at      timestamptz not null default now(),
  unique (category_id, idx),
  unique (category_id, name)
);

create table puzzles (
  id                  bigint generated always as identity primary key,
  puzzle_date         date unique not null,    -- America/Los_Angeles calendar date
  puzzle_number       int unique not null,
  category_id         smallint not null references categories(id),
  list_version        int not null,
  secret_candidate_id bigint not null references candidates(id),
  candidate_count     int not null,            -- N0 snapshot
  status              text not null default 'scheduled'
                      check (status in ('scheduled', 'live', 'closed')),
  created_at          timestamptz not null default now()
);

create table question_groups (
  id             bigint generated always as identity primary key,
  category_id    smallint not null references categories(id),
  canonical_text text not null,
  embedding      real[] not null,              -- 384 floats (all-MiniLM-L6-v2); loaded into memory
  moderation     text not null default 'pending'
                 check (moderation in ('pending', 'approved', 'rejected')),
  created_at     timestamptz not null default now(),
  unique (category_id, canonical_text)
);

create table question_labels (
  group_id       bigint not null references question_groups(id),
  list_version   int not null,
  prompt_version text not null,                -- 'label_v1', 'label_v1-strong'
  model          text not null,
  labels         text not null,                -- one char per idx: Y/N/U/?
  status         text not null default 'partial'
                 check (status in ('partial', 'ready', 'review')),
  created_at     timestamptz not null default now(),
  updated_at     timestamptz not null default now(),
  primary key (group_id, list_version, prompt_version)
);

create table raw_questions (
  id                 bigint generated always as identity primary key,
  category_id        smallint not null references categories(id),
  normalized_text    text not null,
  classifier_version text not null,            -- 'classify_v1'
  kind               text not null check (kind in ('question', 'guess', 'invalid')),
  group_id           bigint references question_groups(id),
  negated            boolean not null default false,
  guess_candidate_id bigint references candidates(id),
  invalid_reason     text,
  created_at         timestamptz not null default now(),
  unique (category_id, normalized_text, classifier_version)
);

create table players (
  id                   uuid primary key,       -- random, created by the web server
  nickname             text,
  nickname_status      text not null default 'none'
                       check (nickname_status in ('none', 'pending', 'approved', 'rejected')),
  credit_opt_in        boolean not null default false,
  play_streak          int not null default 0,
  win_streak           int not null default 0,
  last_finished_date   date,
  last_freeze_used_on  date,
  created_at           timestamptz not null default now()
);

create table sessions (
  id            bigint generated always as identity primary key,
  player_id     uuid not null references players(id),
  puzzle_id     bigint not null references puzzles(id),
  state_mask    bytea not null,                -- possibilities after the last scored move
  scored_through int not null default 0,       -- highest move_no already scored
  counted_moves int not null default 0,
  refunds_used  int not null default 0,
  solved        boolean,                       -- null while playing
  efficiency    smallint,                      -- 0..100, null until final
  rarity_pct    smallint,                      -- filled by the aggregate job
  too_lucky     boolean not null default false,
  finished_at   timestamptz,
  started_at    timestamptz not null default now(),
  created_at    timestamptz not null default now(),
  unique (player_id, puzzle_id)
);

create table moves (
  id                 bigint generated always as identity primary key,
  session_id         bigint not null references sessions(id),
  move_no            int not null,             -- 1-based, includes refunded moves
  kind               text not null check (kind in ('question', 'guess')),
  raw_question_id    bigint references raw_questions(id),
  group_id           bigint references question_groups(id),   -- null for guesses
  negated            boolean not null default false,
  guess_candidate_id bigint references candidates(id),        -- null for questions
  answer             char(1) not null check (answer in ('Y', 'N', 'U')),
  counted            boolean not null,
  refunded           boolean not null default false,
  n_before           int,                      -- null until scored
  n_after            int,
  expected_bits      real,
  created_at         timestamptz not null default now(),
  unique (session_id, move_no)
);
create index moves_group_idx on moves (group_id);
create index moves_session_idx on moves (session_id);

create table flags (
  id         bigint generated always as identity primary key,
  move_id    bigint not null references moves(id),
  player_id  uuid not null references players(id),
  reason     text,
  created_at timestamptz not null default now(),
  unique (move_id, player_id)
);

create table daily_aggregates (
  puzzle_id   bigint not null references puzzles(id),
  kind        text not null check (kind in ('live', 'final')),
  data        jsonb not null,                  -- shape: docs/06-api.md, GET /api/crowd-map
  computed_at timestamptz not null default now(),
  created_at  timestamptz not null default now(),
  primary key (puzzle_id, kind)
);

create table cost_log (
  id            bigint generated always as identity primary key,
  purpose       text not null check (purpose in ('classify', 'verify', 'label_secret', 'label_batch', 'relabel', 'eval')),
  model         text not null,
  input_tokens  int not null,
  output_tokens int not null,
  usd           numeric(10, 6) not null,
  created_at    timestamptz not null default now()
);
create index cost_log_day_idx on cost_log (created_at);
```

## 3. Security
- Run `alter table <t> enable row level security;` on every table, with **no** policies for `anon` or `authenticated`. The engine connects with the server-side connection string (it bypasses RLS). The browser and the web server never get database credentials.
- No personal data. A player is a random UUID plus an optional nickname. IP addresses are used in memory for rate limits and are not stored.

## 4. Retention
- `raw_questions.normalized_text` is kept, because it's the cache. It's never shown to other players.
- Deleting a player on request: delete their `flags`, `moves`, `sessions` and `players` row. Daily aggregates already published stay as they are, since they're anonymous counts.

## 5. Migration plan
- `0001_init.sql`: everything above.
- `0002_seed_animals_category.sql`: inserts the `categories` row. Candidates are loaded by `pipeline/load_candidates.py`, not by migration.
- Each later change gets a new numbered file. Update this doc in the same PR.
