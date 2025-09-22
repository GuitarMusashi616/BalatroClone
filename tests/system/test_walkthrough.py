from balatro_clone.adapters.config import build_default_container
from balatro_clone.application.commands import DrawCards, PlayHand, StartNewRun


def test_end_to_end_walkthrough_runs():
    container = build_default_container(seed=7)
    container.start_new_run.handle(StartNewRun(starting_money=5, deck_seed=2))
    drawn_ids = container.draw_cards.handle(DrawCards(count=5))
    result = container.play_hand.handle(PlayHand(card_ids=drawn_ids[:5]))

    assert result.total() > 0
    assert container.metrics.counts["hands.played"] == 1
