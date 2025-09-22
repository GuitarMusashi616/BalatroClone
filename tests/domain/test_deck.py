from balatro_clone.adapters.in_memory import FakeRandom, FisherYatesShuffler
from balatro_clone.domain.card import Card, Rank, Suit
from balatro_clone.domain.deck import Deck


def make_card(identifier: str, value: int) -> Card:
    return Card(id=identifier, rank=Rank(value=value, label=str(value)), suit=Suit(label="Spades"))


def test_draw_and_reshuffle_cycle():
    cards = [make_card(str(i), 2 + i) for i in range(5)]
    deck = Deck(draw_pile=list(cards))
    rng = FakeRandom(seed=1)
    shuffler = FisherYatesShuffler()

    deck.shuffle(rng, shuffler)
    drawn = deck.draw(2)
    assert len(drawn) == 2
    assert len(deck.draw_pile) == 3

    deck.discard(drawn)
    assert len(deck.discard_pile) == 2

    deck.reshuffle_discard_into_draw(rng, shuffler)
    assert len(deck.discard_pile) == 0
    assert len(deck.draw_pile) == 5


def test_draw_insufficient_cards_errors():
    cards = [make_card(str(i), 2 + i) for i in range(2)]
    deck = Deck(draw_pile=list(cards))
    try:
        deck.draw(3)
    except ValueError as exc:
        assert "not enough cards" in str(exc)
    else:
        raise AssertionError("expected ValueError when drawing too many cards")
