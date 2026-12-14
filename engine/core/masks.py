"""Bitmask helpers over candidate ``idx``.

A set of candidates is a Python ``int`` where bit ``i`` is candidate ``idx = i``.
Each question group is two masks, ``mask_y`` and ``mask_u``. The No set is
derived as ``all & ~mask_y & ~mask_u`` (docs/02-scoring.md §11).
"""

from collections.abc import Iterable


def masks_from_labels(labels: str) -> tuple[int, int]:
    """Build ``(mask_y, mask_u)`` from a label string with one char per idx.

    Raises ``ValueError`` on ``?`` (not labeled yet) or any other unknown char,
    since a half-labeled group must never be used for scoring.
    """
    mask_y = 0
    mask_u = 0
    for idx, label in enumerate(labels):
        if label == "Y":
            mask_y |= 1 << idx
        elif label == "U":
            mask_u |= 1 << idx
        elif label != "N":
            raise ValueError(f"label {label!r} at idx {idx} is not Y, N or U")
    return mask_y, mask_u


def all_mask(size: int, inactive: Iterable[int]) -> int:
    """The starting state: every idx in ``range(size)`` except inactive ones."""
    mask = (1 << size) - 1
    for idx in inactive:
        if not 0 <= idx < size:
            raise ValueError(f"inactive idx {idx} is outside 0..{size - 1}")
        mask &= ~(1 << idx)
    return mask


def negate(mask_y: int, mask_u: int, all_mask: int) -> tuple[int, int]:
    """Masks for the negated question: Y and N swap, U stays U."""
    mask_n = all_mask & ~mask_y & ~mask_u
    return mask_n, mask_u


def guess_masks(idx: int) -> tuple[int, int]:
    """A guess needs no labels: the guessed candidate is Y and everyone else is N."""
    return 1 << idx, 0


def to_bytes(mask: int, max_idx: int) -> bytes:
    """Serialize for a ``bytea`` column: little-endian, long enough for ``max_idx``."""
    if mask >> (max_idx + 1):
        raise ValueError(f"mask has bits past max_idx {max_idx}")
    return mask.to_bytes((max_idx + 8) // 8, "little")


def from_bytes(data: bytes) -> int:
    return int.from_bytes(data, "little")
