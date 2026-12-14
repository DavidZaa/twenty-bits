"""Bits scoring (docs/02-scoring.md). Pure functions, float64 throughout; round only for display."""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from core.types import Label, MoveKind, Quality

GREEN_MIN = 0.90
YELLOW_MIN = 0.50
MIN_PLAYERS_FOR_RARITY = 50

# Expected bits can't exceed 1. Allow float noise on a perfect split, nothing more.
_BITS_SLACK = 1e-9


@dataclass(frozen=True, slots=True)
class ScoredMove:
    """What efficiency and quality need to know about one stored move."""

    kind: MoveKind
    expected_bits: float
    refunded: bool = False  # one of the first 3 Kind of answers; questions only
    correct: bool = False  # the guess was right; guesses only

    def __post_init__(self) -> None:
        if self.kind == "guess" and self.refunded:
            raise ValueError("a guess can't be refunded")
        if self.kind == "question" and self.correct:
            raise ValueError("only a guess can be correct")
        if not -_BITS_SLACK <= self.expected_bits <= 1 + _BITS_SLACK:
            raise ValueError(f"expected_bits {self.expected_bits} is outside 0..1")


def split(state: int, mask_y: int, mask_u: int) -> tuple[int, int, int]:
    """Count ``(y, m, u)`` among the candidates still in ``state``."""
    y = (state & mask_y).bit_count()
    u = (state & mask_u).bit_count()
    m = state.bit_count() - y - u
    return y, m, u


def expected_bits(y: int, m: int, u: int) -> float:
    """How evenly a question splits the state, before the answer (§3).

    ``E = (y/n)·log2(n/(y+u)) + (m/n)·log2(n/(m+u))``, where a zero-count term is 0.
    With ``u = 0`` this is the binary entropy of the split; ambiguity lowers it.
    """
    if min(y, m, u) < 0:
        raise ValueError(f"counts must be non-negative, got y={y} m={m} u={u}")
    n = y + m + u
    if n == 0:
        return 0.0
    total = 0.0
    if y:
        total += y / n * math.log2(n / (y + u))
    if m:
        total += m / n * math.log2(n / (m + u))
    return total


def apply_answer(state: int, mask_y: int, mask_u: int, all_mask: int, answer: Label) -> int:
    """The conservative state update (§2): U candidates are never ruled out."""
    if answer == "U":
        return state
    mask_n = all_mask & ~mask_y & ~mask_u
    keep = mask_y if answer == "Y" else mask_n
    return state & (keep | mask_u)


def realized_bits(n_before: int, n_after: int) -> float:
    """What the answer actually ruled out, ``log2(n / |S'|)`` (§4). Shown as counts, not bits."""
    if n_after <= 0 or n_after > n_before:
        raise ValueError(f"need 0 < n_after <= n_before, got {n_after} and {n_before}")
    return math.log2(n_before / n_after)


def efficiency(moves: Sequence[ScoredMove]) -> int | None:
    """The headline score: mean expected bits as a whole percent (§5).

    Refunded Kind of answers and the final correct guess are left out; wrong
    guesses count. ``None`` when nothing is left to average (a first-move solve).
    Halves round up, so 12.5 shows as 13.
    """
    scored = [mv.expected_bits for mv in moves if not mv.refunded and not mv.correct]
    if not scored:
        return None
    return math.floor(100 * math.fsum(scored) / len(scored) + 0.5)


def quality(move: ScoredMove) -> Quality:
    """The share-grid square for a move (§6)."""
    if move.kind == "guess":
        return "target" if move.correct else "black"
    if move.refunded:
        return "white"
    if move.expected_bits >= GREEN_MIN:
        return "green"
    if move.expected_bits >= YELLOW_MIN:
        return "yellow"
    return "red"


def path_rarity(shares: Sequence[float]) -> float:
    """Mean surprisal of a player's questions, ``mean(-log2 p_g)`` (§10).

    ``shares`` holds, for each counted non-guess move, the fraction of finished
    players who asked that group at any point.
    """
    if not shares:
        raise ValueError("path rarity needs at least one question")
    for p in shares:
        if not 0 < p <= 1:
            raise ValueError(f"share {p} is not in (0, 1]")
    return math.fsum(-math.log2(p) for p in shares) / len(shares)


def rarity_percentile(player_rarity: float, population: Sequence[float]) -> int | None:
    """Share of finished players with a strictly lower rarity, rounded down (§10).

    ``None`` below ``MIN_PLAYERS_FOR_RARITY`` finished players, where the
    percentile would be noise. The caller leaves ``too_lucky`` sessions out.
    """
    if len(population) < MIN_PLAYERS_FOR_RARITY:
        return None
    lower = sum(1 for r in population if r < player_rarity)
    return 100 * lower // len(population)
