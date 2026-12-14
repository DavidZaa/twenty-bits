"""Label strings, bitmasks and their storage format.

Specified in docs/05-data-model.md and docs/02-scoring.md §11.
"""

import pytest

from core.masks import (
    all_mask,
    from_bytes,
    guess_masks,
    masks_from_labels,
    negate,
    to_bytes,
)


def bits(*idxs: int) -> int:
    out = 0
    for i in idxs:
        out |= 1 << i
    return out


class TestMasksFromLabels:
    def test_bit_i_follows_the_label_at_idx_i(self) -> None:
        mask_y, mask_u = masks_from_labels("YNNUUY")
        assert mask_y == bits(0, 5)
        assert mask_u == bits(3, 4)

    def test_n_labels_set_no_bits(self) -> None:
        assert masks_from_labels("NNN") == (0, 0)

    def test_empty_string_gives_empty_masks(self) -> None:
        assert masks_from_labels("") == (0, 0)

    def test_unlabeled_slot_is_rejected(self) -> None:
        # '?' means labeling isn't finished; masks are only built for ready groups.
        with pytest.raises(ValueError, match="idx 2"):
            masks_from_labels("YN?N")

    def test_unknown_character_is_rejected(self) -> None:
        with pytest.raises(ValueError, match="idx 1"):
            masks_from_labels("Yx")


class TestAllMask:
    def test_every_candidate_active(self) -> None:
        assert all_mask(4, inactive=()) == 0b1111

    def test_inactive_candidates_are_cleared(self) -> None:
        assert all_mask(6, inactive=(1, 4)) == bits(0, 2, 3, 5)

    def test_out_of_range_inactive_idx_is_rejected(self) -> None:
        with pytest.raises(ValueError):
            all_mask(3, inactive=(3,))


class TestNegate:
    def test_swaps_y_and_n_and_keeps_u(self) -> None:
        everything = all_mask(6, inactive=())
        mask_y, mask_u = masks_from_labels("YNNUUY")
        neg_y, neg_u = negate(mask_y, mask_u, everything)
        assert neg_y == bits(1, 2)
        assert neg_u == mask_u

    def test_negating_twice_is_identity(self) -> None:
        everything = all_mask(6, inactive=())
        mask_y, mask_u = masks_from_labels("YNNUUY")
        assert negate(*negate(mask_y, mask_u, everything), everything) == (mask_y, mask_u)

    def test_inactive_candidates_never_become_yes(self) -> None:
        everything = all_mask(4, inactive=(2,))
        mask_y, mask_u = masks_from_labels("YNNN")
        neg_y, _ = negate(mask_y, mask_u, everything)
        assert neg_y == bits(1, 3)


class TestGuessMasks:
    def test_only_the_guessed_candidate_is_yes(self) -> None:
        assert guess_masks(7) == (bits(7), 0)


class TestBytesRoundTrip:
    @pytest.mark.parametrize("mask", [0, 1, bits(0, 7), bits(8), bits(3, 1999), (1 << 2000) - 1])
    def test_round_trip(self, mask: int) -> None:
        assert from_bytes(to_bytes(mask, max_idx=1999)) == mask

    def test_layout_is_little_endian(self) -> None:
        # idx 0 is the lowest bit of the first byte; idx 8 starts the second byte.
        assert to_bytes(bits(0, 8, 9), max_idx=15) == bytes([0b0000_0001, 0b0000_0011])

    def test_length_covers_max_idx(self) -> None:
        assert len(to_bytes(0, max_idx=7)) == 1
        assert len(to_bytes(0, max_idx=8)) == 2

    def test_bits_past_max_idx_are_rejected(self) -> None:
        with pytest.raises(ValueError):
            to_bytes(bits(16), max_idx=15)
