# 06 · API contract

**Bottom line:** the browser talks only to the web app's `/api/*` routes. Each route forwards to the engine's matching `/v1/*` route, adding `X-Engine-Key` and `X-Player-Id`. Both halves code against this file, so it's how the two of you work in parallel. Change it only in a PR you both review.

## 1. Conventions
- JSON in and out. Field names are camelCase.
- Errors: `{"error": {"code": "string", "message": "human text"}}` with a matching HTTP status.
- The player id comes from the httpOnly `pid` cookie. The web server creates it on the first request if it's missing (`crypto.randomUUID()`).
- Web to engine headers: `X-Engine-Key: <ENGINE_SHARED_SECRET>` and `X-Player-Id: <uuid>`. The engine returns 401 if the key is missing or wrong.
- Mirror these types in `web/lib/api-types.ts` and as pydantic models in `engine/app/schemas.py`.

## 2. Shared types (TypeScript)
```ts
type Answer = "yes" | "no" | "kind_of";
type Quality = "green" | "yellow" | "red" | "white" | "black" | "target";
// white = refunded Kind of, black = wrong guess, target = correct guess

type MoveScore =
  | { status: "pending" }
  | { status: "ready"; expectedBits: number; quality: Quality; nBefore: number; nAfter: number };

interface Move {
  moveNo: number;               // 1-based, includes refunded moves
  kind: "question" | "guess";
  playerText: string;           // the player's own text (only ever sent to its owner)
  readAs: string | null;        // canonical text when it differs from playerText; for guesses "Is it a <name>?"
  answer: Answer;
  counted: boolean;
  refunded: boolean;
  score: MoveScore;
}

type GameStatus = "playing" | "solved" | "failed";

interface GameState {
  sessionId: string;
  status: GameStatus;
  questionsUsed: number;        // counted moves
  refundsUsed: number;          // 0..3
  possibilitiesLeft: number | null; // null while the latest move is unscored
  moves: Move[];
}
```

## 3. Endpoints

### `GET /api/today`
```ts
// 200
{
  puzzleNumber: number;
  date: string;                 // "2027-01-05", America/Los_Angeles
  category: { slug: string; name: string; emoji: string };
  candidateCount: number;
  maxQuestions: 20;
  maxRefunds: 3;
  yesterday: null | {
    puzzleNumber: number;
    secretName: string;
    wikiUrl: string | null;
    questionOfTheDay: { text: string; expectedBits: number; creditedTo: string | null } | null;
  };
}
```

### `POST /api/game/start`
Creates the session if needed and returns the full state (it resumes on reload). Body: `{}`.
```ts
// 200
GameState
```

### `POST /api/game/ask`
Body: `{ sessionId: string; text: string }`
```ts
// 200, the move was accepted
{ result: "answered"; move: Move; game: GameState }
// 200, not counted, nothing stored as a move
{ result: "rejected";
  reason: "not_yes_no" | "not_in_list" | "off_topic" | "offensive" | "too_long" | "too_vague" | "duplicate" | "unavailable";
  message: string;
  previousAnswer?: Answer }      // only when reason = "duplicate"
// 409 game already over · 429 rate limited (Retry-After header)
```

### `POST /api/game/guess`
Body: `{ sessionId: string; candidateId: number }`. Same responses as `ask`. When the guess is right, `game.status` is `"solved"`.

### `GET /api/game/{sessionId}/scores?since={moveNo}`
Poll every 1.5 s while any move is `pending` (stop when the tab is hidden).
```ts
// 200
{ moves: Move[];                 // moves with moveNo > since whose score changed, plus any still pending
  possibilitiesLeft: number | null;
  allScored: boolean }
```

### `GET /api/game/{sessionId}/result`
Only after the game is over (409 otherwise). Polling `scores` until `allScored` is true lets the reveal show final numbers.
```ts
// 200
{ solved: boolean;
  questionsUsed: number;
  efficiency: number | null;     // null for a first-move solve
  secret: { name: string; wikiUrl: string | null; funFact: string | null };
  path: number[];                // possibilities after each counted move, starting with N0
  shareText: string;             // exactly as in docs/01-game-spec.md section 5
  rarityPercentile: number | null }
```

### `GET /api/candidates?q={prefix}`
Autocomplete for guesses. Matches names and aliases, case-insensitive, at most 8 results, after 2 or more characters.
```ts
// 200
{ items: { id: number; name: string }[] }
```

### `GET /api/crowd-map?date={YYYY-MM-DD}`
Today's map returns 403 unless this player has finished today's game. Past days are public.
```ts
// 200
{ kind: "live" | "final";
  computedAt: string;            // ISO timestamp
  players: number;
  solveRate: number;             // 0..1
  medianQuestions: number | null;
  medianEfficiency: number | null;
  topOpeners: { text: string; share: number; expectedBits: number }[];
  questionOfTheDay: { text: string; expectedBits: number; creditedTo: string | null } | null;
  tree: TreeNode;                // root text is null
  you: null | { rarityPercentile: number | null; uniqueQuestions: string[] } }

interface TreeNode {
  text: string | null;           // canonical question, or "Is it a <name>?" for guesses
  answer: Answer | null;         // answer on the edge into this node
  players: number;
  share: number;                 // of finished players
  isYou: boolean;
  children: TreeNode[];
}
```

### `POST /api/flag`
Body: `{ sessionId: string; moveNo: number; reason?: string }`, then `204`. One flag per (move, player).

### `GET /api/me`
```ts
// 200
{ nickname: string | null; nicknameStatus: "none" | "pending" | "approved" | "rejected";
  creditOptIn: boolean; playStreak: number; winStreak: number; freezeAvailable: boolean }
```

### `POST /api/me/nickname`
Body: `{ nickname: string; creditOptIn: boolean }`
```ts
// 200
{ status: "approved" | "rejected"; message?: string }
```

## 4. Engine-only admin endpoints (header `X-Admin-Key: <ADMIN_KEY>`)
| Method and path | Purpose |
|---|---|
| `POST /v1/admin/jobs/aggregate` | Recompute the live crowd map for today and finalize any closed day that isn't finalized yet. The scheduler calls this hourly and every 5 minutes. |
| `POST /v1/admin/relabel/{groupId}` | Relabel a disputed group with the strong model (`03-engine.md` section 6) |
| `GET /v1/admin/costs?days=7` | Spend per day and per purpose, from `cost_log` |
| `GET /v1/admin/flags?status=open` | Flagged answers to review |
| `GET /healthz` | Liveness, no auth |

## 5. Versioning
- Breaking changes to `/api/*` need a decision row in `13-decisions.md` and a coordinated PR. While there are no outside clients, there's no `/v2`.
