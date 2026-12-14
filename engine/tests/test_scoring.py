"""Scoring math, checked against the vectors in docs/02-scoring.md (§8, §9, §10, §12)."""

import pytest

from core.masks import all_mask, negate
from core.scoring import (
    MIN_PLAYERS_FOR_RARITY,
    ScoredMove,
    apply_answer,
    efficiency,
    expected_bits,
    path_rarity,
    quality,
    rarity_percentile,
    realized_bits,
    split,
)

TOL = 1e-4  # The doc's vectors are given to 4 decimals.


def build_group(state: int, y: int, m: int, u: int) -> tuple[int, int]:
    """Label the candidates in ``state`` so exactly y are Y, m are N and u are U.

    Walks the set bits of ``state`` in idx order: the first y become Y, the
    next m become N, the rest U. Candidates outside ``state`` are left N.
    """
    assert y + m + u == state.bit_count()
    mask_y = mask_u = 0
    seen = 0
    idx = 0
    while (1 << idx) <= state:
        if state >> idx & 1:
            if seen < y:
                mask_y |= 1 << idx
            elif seen >= y + m:
                mask_u |= 1 << idx
            seen += 1
        idx += 1
    return mask_y, mask_u


# (case, n, y, m, u, E, left if Yes, realized if Yes, left if No, realized if No)
# None marks a "—" in the doc: that answer can't happen for this group.
VECTORS = [
    ("perfect split", 2000, 1000, 1000, 0, 1.0000, 1000, 1.0000, 1000, 1.0000),
    ("good split with ambiguity", 2000, 900, 1000, 100, 0.8812, 1000, 1.0000, 1100, 0.8625),
    ("lopsided", 2000, 40, 1960, 0, 0.1414, 40, 5.6439, 1960, 0.0291),
    ("guess from the full list", 2000, 1, 1999, 0, 0.0062, 1, 10.9658, 1999, 0.0007),
    ("guess between two", 2, 1, 1, 0, 1.0000, 1, 1.0000, 1, 1.0000),
    ("one in four", 4, 1, 3, 0, 0.8113, 1, 2.0000, 3, 0.4150),
    ("useless, everything yes", 500, 500, 0, 0, 0.0000, 500, 0.0000, None, None),
    ("all ambiguous", 300, 0, 0, 300, 0.0000, None, None, None, None),
    ("heavy ambiguity", 1000, 300, 300, 400, 0.3087, 700, 0.5146, 700, 0.5146),
]
VECTOR_IDS = [v[0] for v in VECTORS]


class TestExpectedBits:
    @pytest.mark.parametrize("vec", VECTORS, ids=VECTOR_IDS)
    def test_matches_doc_vector(self, vec: tuple) -> None:
        _, _, y, m, u, e, *_ = vec
        assert expected_bits(y, m, u) == pytest.approx(e, abs=TOL)

    def test_empty_state_is_zero(self) -> None:
        assert expected_bits(0, 0, 0) == 0.0

    def test_ambiguity_always_lowers_the_score(self) -> None:
        assert expected_bits(450, 450, 100) < expected_bits(500, 500, 0)

    def test_negative_counts_are_rejected(self) -> None:
        with pytest.raises(ValueError):
            expected_bits(-1, 3, 0)


class TestSplitAndApplyAnswer:
    @pytest.mark.parametrize("vec", VECTORS, ids=VECTOR_IDS)
    def test_counts_and_possibilities_left(self, vec: tuple) -> None:
        _, n, y, m, u, _, left_yes, r_yes, left_no, r_no = vec
        state = all_mask(n, inactive=())
        mask_y, mask_u = build_group(state, y, m, u)

        assert split(state, mask_y, mask_u) == (y, m, u)

        after_yes = apply_answer(state, mask_y, mask_u, state, "Y")
        after_no = apply_answer(state, mask_y, mask_u, state, "N")
        if left_yes is not None:
            assert after_yes.bit_count() == left_yes
            assert realized_bits(n, left_yes) == pytest.approx(r_yes, abs=TOL)
        if left_no is not None:
            assert after_no.bit_count() == left_no
            assert realized_bits(n, left_no) == pytest.approx(r_no, abs=TOL)

    def test_yes_keeps_yes_and_kind_of(self) -> None:
        # idx: 0=Y 1=N 2=U 3=Y 4=N
        everything = all_mask(5, inactive=())
        mask_y, mask_u = 0b01001, 0b00100
        assert apply_answer(everything, mask_y, mask_u, everything, "Y") == 0b01101

    def test_no_keeps_no_and_kind_of(self) -> None:
        everything = all_mask(5, inactive=())
        mask_y, mask_u = 0b01001, 0b00100
        assert apply_answer(everything, mask_y, mask_u, everything, "N") == 0b10110

    def test_kind_of_keeps_everything(self) -> None:
        everything = all_mask(5, inactive=())
        state = 0b10101
        assert apply_answer(state, 0b01001, 0b00100, everything, "U") == state

    def test_never_adds_candidates_back(self) -> None:
        everything = all_mask(5, inactive=())
        state = 0b00011  # only idx 0 and 1 still possible
        assert apply_answer(state, 0b11111, 0, everything, "Y") == state

    def test_negated_question_mirrors_the_base_group(self) -> None:
        # "Is it NOT a mammal?" answered No is the same as "Is it a mammal?" answered Yes.
        everything = all_mask(5, inactive=())
        mask_y, mask_u = 0b01001, 0b00100
        neg_y, neg_u = negate(mask_y, mask_u, everything)
        assert apply_answer(everything, neg_y, neg_u, everything, "N") == apply_answer(
            everything, mask_y, mask_u, everything, "Y"
        )
        assert split(everything, neg_y, neg_u) == (2, 2, 1)

    def test_realized_bits_rejects_an_empty_result(self) -> None:
        with pytest.raises(ValueError):
            realized_bits(10, 0)


def q(e: float, refunded: bool = False) -> ScoredMove:
    return ScoredMove(kind="question", expected_bits=e, refunded=refunded)


def guess(e: float, correct: bool) -> ScoredMove:
    return ScoredMove(kind="guess", expected_bits=e, correct=correct)


class TestWorkedGame:
    """docs/02-scoring.md §9, played move by move through the real functions."""

    # (n, y, m, u, E, answer, left after, realized)
    MOVES = [
        (2000, 420, 1560, 20, 0.7240, "Y", 440, 2.1844),
        (440, 150, 250, 40, 0.7547, "Y", 190, 1.2115),
        (190, 70, 100, 20, 0.7461, "N", 120, 0.6630),
        (120, 1, 119, 0, 0.0695, "N", 119, 0.0121),  # "Is it a giant panda?" (wrong guess)
    ]

    def test_full_game(self) -> None:
        everything = all_mask(2000, inactive=())
        state = everything
        scored: list[ScoredMove] = []
        for i, (n, y, m, u, e, answer, left, realized) in enumerate(self.MOVES):
            assert state.bit_count() == n
            mask_y, mask_u = build_group(state, y, m, u)
            e_actual = expected_bits(*split(state, mask_y, mask_u))
            assert e_actual == pytest.approx(e, abs=TOL)

            state = apply_answer(state, mask_y, mask_u, everything, answer)
            assert state.bit_count() == left
            assert realized_bits(n, left) == pytest.approx(realized, abs=TOL)

            is_guess = i == 3
            scored.append(guess(e_actual, correct=False) if is_guess else q(e_actual))

        assert efficiency(scored) == 57
        assert [quality(mv) for mv in scored] == ["yellow", "yellow", "yellow", "black"]
        assert efficiency(scored[:3]) == 74  # "Without it, the player was at 74%."


class TestEfficiency:
    def test_first_move_solve_has_no_efficiency(self) -> None:
        assert efficiency([guess(0.0062, correct=True)]) is None

    def test_no_moves_has_no_efficiency(self) -> None:
        assert efficiency([]) is None

    def test_final_correct_guess_is_excluded(self) -> None:
        assert efficiency([q(0.8), q(0.6), guess(1.0, correct=True)]) == 70

    def test_wrong_guesses_are_included(self) -> None:
        assert efficiency([q(0.8), guess(0.0, correct=False)]) == 40

    def test_refunded_kind_of_is_excluded(self) -> None:
        assert efficiency([q(0.8), q(0.1, refunded=True), q(0.6)]) == 70

    def test_counted_kind_of_is_included(self) -> None:
        # The 4th Kind of in a game is counted, so its E is averaged in.
        moves = [q(0.9, refunded=True)] * 3 + [q(0.9), q(0.3)]
        assert efficiency(moves) == 60

    def test_failed_game_averages_all_twenty(self) -> None:
        assert efficiency([q(1.0)] * 10 + [q(0.5)] * 10) == 75

    def test_only_refunds_then_solve_has_no_efficiency(self) -> None:
        assert efficiency([q(0.5, refunded=True), guess(1.0, correct=True)]) is None

    def test_halves_round_up(self) -> None:
        # 12.5 is exact in float64; Python's round() would give 12 (banker's rounding).
        assert efficiency([q(0.125), q(0.125)]) == 13


class TestQuality:
    @pytest.mark.parametrize(
        ("e", "expected"),
        [
            (1.0, "green"),
            (0.90, "green"),
            (0.8999, "yellow"),
            (0.50, "yellow"),
            (0.4999, "red"),
            (0.0, "red"),
        ],
    )
    def test_question_thresholds(self, e: float, expected: str) -> None:
        assert quality(q(e)) == expected

    def test_refunded_kind_of_is_white(self) -> None:
        assert quality(q(0.95, refunded=True)) == "white"

    def test_wrong_guess_is_black_whatever_its_score(self) -> None:
        assert quality(guess(1.0, correct=False)) == "black"

    def test_correct_guess_is_the_target(self) -> None:
        assert quality(guess(0.0062, correct=True)) == "target"


class TestScoredMoveValidation:
    def test_a_guess_cannot_be_refunded(self) -> None:
        with pytest.raises(ValueError):
            ScoredMove(kind="guess", expected_bits=0.5, refunded=True)

    def test_a_question_cannot_be_correct(self) -> None:
        with pytest.raises(ValueError):
            ScoredMove(kind="question", expected_bits=0.5, correct=True)

    def test_bits_must_be_between_zero_and_one(self) -> None:
        with pytest.raises(ValueError):
            q(1.2)


class TestPathRarity:
    def test_doc_example(self) -> None:
        assert path_rarity([0.62, 0.08, 0.004]) == pytest.approx(4.0998, abs=TOL)

    def test_a_question_everyone_asked_is_not_rare(self) -> None:
        assert path_rarity([1.0]) == 0.0

    def test_needs_at_least_one_question(self) -> None:
        with pytest.raises(ValueError):
            path_rarity([])

    @pytest.mark.parametrize("p", [0.0, -0.1, 1.5])
    def test_shares_must_be_valid_probabilities(self, p: float) -> None:
        with pytest.raises(ValueError):
            path_rarity([0.5, p])

    def test_percentile_is_share_of_players_strictly_lower(self) -> None:
        population = [float(r) for r in range(50)]
        assert rarity_percentile(10.0, population) == 20

    def test_percentile_rounds_down(self) -> None:
        population = [float(r) for r in range(51)]  # 17 of 51 lower = 33.3%
        assert rarity_percentile(17.0, population) == 33

    def test_ties_do_not_count_as_lower(self) -> None:
        assert rarity_percentile(1.0, [1.0] * 60) == 0

    def test_needs_a_big_enough_crowd(self) -> None:
        assert MIN_PLAYERS_FOR_RARITY == 50
        assert rarity_percentile(3.0, [1.0] * 49) is None
