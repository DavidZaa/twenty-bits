"""Game rules: what happens to one resolved player input (docs/01-game-spec.md §2).

By the time input reaches these rules, the engine has already turned the
player's text into one of three things: an invalid input, a question group
with the secret's label, or a guessed candidate. ``next_move_rules`` decides
whether that becomes a stored move, and returns the session as it is after.

Scoring isn't done here. Expected bits need every candidate's label, which can
arrive seconds later, so ``core.scoring`` runs separately, move by move.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from types import MappingProxyType
from typing import Literal

from core.types import GameStatus, Label, MoveKind

MAX_COUNTED = 20
MAX_REFUNDS = 3

# Reasons the engine can reject input before the rules see it, as named in docs/06-api.md.
InvalidReason = Literal[
    "not_yes_no", "not_in_list", "off_topic", "offensive", "too_long", "too_vague", "unavailable"
]
RejectReason = InvalidReason | Literal["duplicate"]

# What a player has already asked: a question group, or a guess at one candidate.
AskKey = tuple[Literal["group", "guess"], int]


@dataclass(frozen=True, slots=True)
class Invalid:
    reason: InvalidReason


@dataclass(frozen=True, slots=True)
class ResolvedQuestion:
    group_id: int
    negated: bool
    secret_label: Label  # the secret's label for the group itself, before negation


@dataclass(frozen=True, slots=True)
class ResolvedGuess:
    candidate_idx: int


Resolved = Invalid | ResolvedQuestion | ResolvedGuess


@dataclass(frozen=True, slots=True)
class SessionState:
    """One player's game, mirroring the ``sessions`` row plus what they've asked."""

    secret_idx: int
    state_mask: int  # candidates still possible after the last *scored* move
    moves_made: int = 0  # includes refunded moves, so it's also the last move_no
    counted_moves: int = 0
    refunds_used: int = 0
    status: GameStatus = "playing"
    too_lucky: bool = False
    # AskKey -> the base answer (before any negation) given the first time it was asked
    asked: Mapping[AskKey, Label] = field(default_factory=lambda: MappingProxyType({}))

    @classmethod
    def new(cls, secret_idx: int, state_mask: int) -> "SessionState":
        if not state_mask >> secret_idx & 1:
            raise ValueError(f"secret idx {secret_idx} isn't in the starting state")
        return cls(secret_idx=secret_idx, state_mask=state_mask)


@dataclass(frozen=True, slots=True)
class Accepted:
    """The input becomes move ``move_no``. Store it, then replace the session."""

    move_no: int
    kind: MoveKind
    answer: Label  # as shown to the player, after negation
    counted: bool
    refunded: bool
    correct: bool  # guesses only
    ends_game: Literal["solved", "failed"] | None
    note: Literal["ruled_out"] | None  # a guess the player's earlier answers had already ruled out
    session_after: SessionState


@dataclass(frozen=True, slots=True)
class Rejected:
    """Not a move: reply with ``reason`` and store nothing."""

    reason: RejectReason
    previous_answer: Label | None = None  # set for duplicates, in the new input's phrasing


@dataclass(frozen=True, slots=True)
class GameAlreadyOver:
    """The game ended before this input arrived (the API answers 409)."""

    status: GameStatus


MoveDecision = Accepted | Rejected | GameAlreadyOver


def flip(label: Label) -> Label:
    """Answer for the negated question: Y and N swap, U stays."""
    if label == "Y":
        return "N"
    if label == "N":
        return "Y"
    return "U"


def next_move_rules(session: SessionState, resolved: Resolved) -> MoveDecision:
    """Decide what one resolved input does to a game. Pure: the caller stores the result.

    Order matters: a finished game turns everything away, then invalid input,
    then duplicates. Only then does the input become a move.
    """
    if session.status != "playing":
        return GameAlreadyOver(status=session.status)
    if isinstance(resolved, Invalid):
        return Rejected(reason=resolved.reason)
    if isinstance(resolved, ResolvedQuestion):
        return _question(session, resolved)
    return _guess(session, resolved)


def _question(session: SessionState, q: ResolvedQuestion) -> MoveDecision:
    key: AskKey = ("group", q.group_id)
    if key in session.asked:
        earlier = session.asked[key]
        return Rejected(reason="duplicate", previous_answer=flip(earlier) if q.negated else earlier)

    answer = flip(q.secret_label) if q.negated else q.secret_label
    refunded = answer == "U" and session.refunds_used < MAX_REFUNDS
    return _accept(
        session,
        key=key,
        base_answer=q.secret_label,
        kind="question",
        answer=answer,
        refunded=refunded,
        correct=False,
        note=None,
    )


def _guess(session: SessionState, g: ResolvedGuess) -> MoveDecision:
    key: AskKey = ("guess", g.candidate_idx)
    if key in session.asked:
        return Rejected(reason="duplicate", previous_answer=session.asked[key])

    correct = g.candidate_idx == session.secret_idx
    answer: Label = "Y" if correct else "N"
    # state_mask only shrinks, so a candidate missing from it is ruled out for sure.
    # One ruled out by a move that isn't scored yet gets no note, which is fine.
    ruled_out = not session.state_mask >> g.candidate_idx & 1
    return _accept(
        session,
        key=key,
        base_answer=answer,
        kind="guess",
        answer=answer,
        refunded=False,
        correct=correct,
        note="ruled_out" if ruled_out else None,
    )


def _accept(
    session: SessionState,
    *,
    key: AskKey,
    base_answer: Label,
    kind: MoveKind,
    answer: Label,
    refunded: bool,
    correct: bool,
    note: Literal["ruled_out"] | None,
) -> Accepted:
    counted = not refunded
    counted_moves = session.counted_moves + counted

    ends_game: Literal["solved", "failed"] | None = None
    if correct:
        ends_game = "solved"
    elif counted_moves == MAX_COUNTED:
        ends_game = "failed"

    after = replace(
        session,
        moves_made=session.moves_made + 1,
        counted_moves=counted_moves,
        refunds_used=session.refunds_used + refunded,
        status=ends_game or "playing",
        # The winning guess was the only counted move: nothing to score, so no efficiency.
        too_lucky=correct and counted_moves == 1,
        asked=MappingProxyType({**session.asked, key: base_answer}),
    )
    return Accepted(
        move_no=after.moves_made,
        kind=kind,
        answer=answer,
        counted=counted,
        refunded=refunded,
        correct=correct,
        ends_game=ends_game,
        note=note,
        session_after=after,
    )
