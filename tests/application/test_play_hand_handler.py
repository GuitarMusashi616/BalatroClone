from balatro_clone.adapters.config import build_default_container
from balatro_clone.application.commands import DiscardCards, DrawCards, PlayHand, StartNewRun
from balatro_clone.domain.events import HandScoredEvent


def test_play_hand_updates_run_and_emits_event():
    container = build_default_container(seed=42)

    run = container.start_new_run.handle(StartNewRun(starting_money=10, deck_seed=1))
    assert run.money == 10

    container.draw_cards.handle(DrawCards(count=5))
    run = container.run_repository.load()
    unique_cards = []
    seen_ranks = set()
    for card in run.hand_cards:
        if card.rank.value not in seen_ranks:
            unique_cards.append(card)
            seen_ranks.add(card.rank.value)
        if len(unique_cards) == 3:
            break
    selected_cards = unique_cards
    selected_ids = [card.id for card in selected_cards]

    result = container.play_hand.handle(PlayHand(card_ids=selected_ids))

    assert result.pattern in {meta.name for meta in container.pattern_metadata}
    assert result.total() == result.chips * result.multiplier
    assert run.money == 10 + result.total()
    assert isinstance(container.event_bus.dispatched[-1], HandScoredEvent)
    remaining_hand_ids = {card.id for card in container.run_repository.load().hand_cards}
    assert not remaining_hand_ids.intersection(selected_ids)


def test_discard_handler_replaces_cards():
    container = build_default_container(seed=7)
    container.start_new_run.handle(StartNewRun(starting_money=0, deck_seed=0))

    drawn_ids = container.draw_cards.handle(DrawCards(count=5))
    run = container.run_repository.load()
    original_hand_ids = [card.id for card in run.hand_cards]
    to_discard = original_hand_ids[:2]

    replacements = container.discard_cards.handle(DiscardCards(card_ids=to_discard))

    updated_hand_ids = {card.id for card in container.run_repository.load().hand_cards}
    assert not set(to_discard).intersection(updated_hand_ids)
    for replacement in replacements:
        assert replacement in updated_hand_ids
