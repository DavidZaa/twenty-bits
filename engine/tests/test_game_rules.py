"""Game rules: counted vs refunded, duplicates, guesses and game over.

Specified in docs/01-game-spec.md §2 and docs/02-scoring.md §12 (items 3 and 6).
"""

import random

import pytest

from core.game import (
    MAX_COUNTED,
    MAX_REFUNDS,
    Accepted,
    GameAlreadyOver,
    Invalid,
    Rejected,
    ResolvedGuess,
    ResolvedQuestion,
    SessionState,
    next_move_rules,
)
from core.masks import all_mask
from core.scoring import apply_answer

SECRET = 5
EVERYONE = all_mask(10, inactive=())


def new_session() -> SessionState:
    return SessionState.new(secret_idx=SECRET, state_mask=EVERYONE)


def ask(group_id: int, secret_label: str, negated: bool = False) -> ResolvedQuestion:
    return ResolvedQuestion(group_id=group_id, negated=negated, secret_label=secret_label)


def play(session: SessionState, resolved) -> tuple[Accepted, SessionState]:
    decision = next_move_rules(session, resolved)
    assert isinstance(decision, Accepted), decision
    return decision, decision.session_after


def play_all(session: SessionState, moves) -> SessionState:
    for resolved in moves:
        _, session = play(session, resolved)
    return session


class TestQuestions:
    def test_a_yes_counts(self) -> None:
        move, after = play(new_session(), ask(1, "Y"))
        assert (move.move_no, move.kind, move.answer, move.counted, move.refunded) == (
            1,
            "question",
            "Y",
            True,
            False,
        )
        assert after.counted_moves == 1
        assert after.status == "playing"

    def test_a_no_counts(self) -> None:
        move, after = play(new_session(), ask(1, "N"))
        assert (move.answer, move.counted) == ("N", True)
        assert after.counted_moves == 1

    @pytest.mark.parametrize(("label", "shown"), [("Y", "N"), ("N", "Y"), ("U", "U")])
    def test_negation_flips_yes_and_no_only(self, label: str, shown: str) -> None:
        move, _ = play(new_session(), ask(1, label, negated=True))
        assert move.answer == shown

    def test_move_numbers_run_in_order(self) -> None:
        session = new_session()
        numbers = []
        for group in (1, 2, 3):
            move, session = play(session, ask(group, "N"))
            numbers.append(move.move_no)
        assert numbers == [1, 2, 3]


class TestRefunds:
    def test_first_three_kind_of_are_refunded_and_the_fourth_counts(self) -> None:
        session = new_session()
        results = []
        for group in range(1, 5):
            move, session = play(session, ask(group, "U"))
            results.append((move.answer, move.counted, move.refunded))
        assert results == [("U", False, True)] * 3 + [("U", True, False)]
        assert session.refunds_used == MAX_REFUNDS == 3
        assert session.counted_moves == 1

    def test_refunded_moves_still_take_a_move_number(self) -> None:
        session = play_all(new_session(), [ask(1, "U"), ask(2, "U")])
        move, _ = play(session, ask(3, "Y"))
        assert move.move_no == 3

    def test_refunds_stretch_the_game_to_23_moves(self) -> None:
        session = play_all(new_session(), [ask(g, "U") for g in range(1, 4)])
        session = play_all(session, [ask(g, "N") for g in range(4, 4 + MAX_COUNTED)])
        assert session.status == "failed"
        assert session.moves_made == 23
        assert session.counted_moves == MAX_COUNTED


class TestDuplicates:
    def test_same_group_is_rejected_with_the_earlier_answer(self) -> None:
        session = play_all(new_session(), [ask(7, "Y")])
        decision = next_move_rules(session, ask(7, "Y"))
        assert decision == Rejected(reason="duplicate", previous_answer="Y")

    def test_negated_repeat_shows_the_answer_in_its_own_phrasing(self) -> None:
        # "Is it a mammal?" -> Yes, then "Is it not a mammal?" -> "You already asked that: No."
        session = play_all(new_session(), [ask(7, "Y")])
        decision = next_move_rules(session, ask(7, "Y", negated=True))
        assert decision == Rejected(reason="duplicate", previous_answer="N")

    def test_plain_repeat_of_a_negated_question_unflips_the_answer(self) -> None:
        # "Is it not a mammal?" -> No, then "Is it a mammal?" -> "You already asked that: Yes."
        session = play_all(new_session(), [ask(7, "Y", negated=True)])
        decision = next_move_rules(session, ask(7, "Y"))
        assert decision == Rejected(reason="duplicate", previous_answer="Y")

    def test_repeat_of_a_refunded_kind_of_is_still_a_duplicate(self) -> None:
        session = play_all(new_session(), [ask(7, "U")])
        decision = next_move_rules(session, ask(7, "U"))
        assert decision == Rejected(reason="duplicate", previous_answer="U")

    def test_repeating_a_wrong_guess_is_a_duplicate(self) -> None:
        session = play_all(new_session(), [ResolvedGuess(candidate_idx=2)])
        decision = next_move_rules(session, ResolvedGuess(candidate_idx=2))
        assert decision == Rejected(reason="duplicate", previous_answer="N")

    def test_a_guess_and_a_question_never_collide(self) -> None:
        # group 2 and candidate 2 are unrelated ids.
        session = play_all(new_session(), [ResolvedGuess(candidate_idx=2)])
        move, _ = play(session, ask(2, "Y"))
        assert move.kind == "question"

    def test_rejections_leave_the_session_untouched(self) -> None:
        session = play_all(new_session(), [ask(7, "Y")])
        next_move_rules(session, ask(7, "Y"))
        move, _ = play(session, ask(8, "N"))
        assert move.move_no == 2


class TestInvalidInput:
    @pytest.mark.parametrize(
        "reason",
        [
            "not_yes_no",
            "not_in_list",
            "off_topic",
            "offensive",
            "too_long",
            "too_vague",
            "unavailable",
        ],
    )
    def test_is_rejected_with_its_reason_and_not_counted(self, reason: str) -> None:
        assert next_move_rules(new_session(), Invalid(reason=reason)) == Rejected(reason=reason)


class TestGuesses:
    def test_right_guess_solves_the_game(self) -> None:
        session = play_all(new_session(), [ask(1, "Y")])
        move, after = play(session, ResolvedGuess(candidate_idx=SECRET))
        assert (move.kind, move.answer, move.counted, move.correct) == ("guess", "Y", True, True)
        assert after.status == "solved"
        assert after.counted_moves == 2

    def test_wrong_guess_is_a_counted_no(self) -> None:
        move, after = play(new_session(), ResolvedGuess(candidate_idx=3))
        assert (move.answer, move.counted, move.correct) == ("N", True, False)
        assert after.status == "playing"
        assert move.note is None

    def test_guessing_something_already_ruled_out_gets_a_note(self) -> None:
        ruled_out_3 = EVERYONE & ~(1 << 3)
        session = SessionState.new(secret_idx=SECRET, state_mask=ruled_out_3)
        move, _ = play(session, ResolvedGuess(candidate_idx=3))
        assert (move.answer, move.counted, move.note) == ("N", True, "ruled_out")


class TestGameOver:
    def test_twentieth_counted_question_fails_the_game(self) -> None:
        session = play_all(new_session(), [ask(g, "N") for g in range(1, MAX_COUNTED)])
        assert session.status == "playing"
        move, after = play(session, ask(99, "N"))
        assert move.ends_game == "failed"
        assert after.status == "failed"

    def test_twentieth_move_can_be_a_winning_guess(self) -> None:
        session = play_all(new_session(), [ask(g, "N") for g in range(1, MAX_COUNTED)])
        move, after = play(session, ResolvedGuess(candidate_idx=SECRET))
        assert move.ends_game == "solved"
        assert after.status == "solved"

    def test_twentieth_move_as_a_wrong_guess_fails(self) -> None:
        session = play_all(new_session(), [ask(g, "N") for g in range(1, MAX_COUNTED)])
        _, after = play(session, ResolvedGuess(candidate_idx=1))
        assert after.status == "failed"

    def test_no_more_moves_after_twenty(self) -> None:
        session = play_all(new_session(), [ask(g, "N") for g in range(1, MAX_COUNTED + 1)])
        assert next_move_rules(session, ask(99, "Y")) == GameAlreadyOver(status="failed")

    def test_no_more_moves_after_a_solve(self) -> None:
        session = play_all(new_session(), [ResolvedGuess(candidate_idx=SECRET)])
        assert next_move_rules(session, ask(1, "Y")) == GameAlreadyOver(status="solved")

    def test_game_over_wins_over_invalid_input(self) -> None:
        session = play_all(new_session(), [ResolvedGuess(candidate_idx=SECRET)])
        assert next_move_rules(session, Invalid(reason="off_topic")) == GameAlreadyOver(
            status="solved"
        )

    def test_a_refunded_kind_of_never_ends_the_game(self) -> None:
        session = play_all(new_session(), [ask(g, "N") for g in range(1, MAX_COUNTED)])
        move, after = play(session, ask(99, "U"))
        assert move.refunded
        assert move.ends_game is None
        assert after.status == "playing"


class TestTooLucky:
    def test_solving_on_the_first_move_is_too_lucky(self) -> None:
        _, after = play(new_session(), ResolvedGuess(candidate_idx=SECRET))
        assert after.too_lucky

    def test_refunds_before_a_first_counted_solve_are_still_too_lucky(self) -> None:
        # Refunded Kind of answers narrow nothing, so the guess was still blind.
        session = play_all(new_session(), [ask(1, "U"), ask(2, "U")])
        _, after = play(session, ResolvedGuess(candidate_idx=SECRET))
        assert after.too_lucky

    def test_a_solve_after_a_real_question_is_not_too_lucky(self) -> None:
        session = play_all(new_session(), [ask(1, "Y")])
        _, after = play(session, ResolvedGuess(candidate_idx=SECRET))
        assert not after.too_lucky


class TestSessionValidation:
    def test_secret_must_be_possible_at_the_start(self) -> None:
        with pytest.raises(ValueError):
            SessionState.new(secret_idx=SECRET, state_mask=EVERYONE & ~(1 << SECRET))


def test_the_secret_is_never_ruled_out() -> None:
    """Rules and scoring together: whatever the labels, the secret survives every answer."""
    rng = random.Random(20)
    size = 60
    everyone = all_mask(size, inactive=())
    for _ in range(200):
        secret = rng.randrange(size)
        session = SessionState.new(secret_idx=secret, state_mask=everyone)
        state = everyone
        group = 0
        while session.status == "playing":
            group += 1
            labels = [rng.choice("YNU") for _ in range(size)]
            mask_y = sum(1 << i for i, c in enumerate(labels) if c == "Y")
            mask_u = sum(1 << i for i, c in enumerate(labels) if c == "U")
            negated = rng.random() < 0.3
            move, session = play(session, ask(group, labels[secret], negated=negated))
            if negated:
                mask_y = everyone & ~mask_y & ~mask_u
            state = apply_answer(state, mask_y, mask_u, everyone, move.answer)
            assert state >> secret & 1, "the secret was ruled out"
        assert session.status == "failed"
