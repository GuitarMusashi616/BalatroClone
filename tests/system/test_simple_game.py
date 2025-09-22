from balatro_clone.adapters.config import build_default_container
from balatro_clone.application.commands import StartNewRun


def discard_lowest_card(hand):
    if not hand:
        return []
    lowest = min(hand, key=lambda card: card.rank.value)
    return [lowest.id]


def test_simple_game_service_can_win_and_lose():
    container = build_default_container(seed=15)

    winning_run = container.simple_game.run_three_round_game(
        start_command=StartNewRun(starting_money=0, deck_seed=3),
        required_score=30,
        discard_strategy=discard_lowest_card,
    )

    assert winning_run.total_score > 30
    assert winning_run.won is True

    losing_run = container.simple_game.run_three_round_game(
        start_command=StartNewRun(starting_money=0, deck_seed=4),
        required_score=winning_run.total_score + 100,
        discard_strategy=lambda hand: [],
    )

    assert losing_run.total_score <= winning_run.total_score + 100
    assert losing_run.won is False
