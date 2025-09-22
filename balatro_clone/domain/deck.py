from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, List, Sequence

from balatro_clone.domain.card import Card
from balatro_clone.ports.interfaces import IDeckShuffler, IRandom


@dataclass
class Deck:
    """Aggregate that manages draw and discard piles."""

    draw_pile: List[Card]
    discard_pile: List[Card] = field(default_factory=list)

    def draw(self, count: int) -> List[Card]:
        if count < 0:
            raise ValueError("count must be non-negative")
        if count == 0:
            return []
        if len(self.draw_pile) < count:
            raise ValueError("not enough cards to draw")
        hand, self.draw_pile = self.draw_pile[:count], self.draw_pile[count:]
        return list(hand)

    def discard(self, cards: Iterable[Card]) -> None:
        self.discard_pile.extend(cards)

    def reset(self, cards: Sequence[Card], rng: IRandom, shuffler: IDeckShuffler) -> None:
        self.draw_pile = list(cards)
        self.discard_pile.clear()
        self.shuffle(rng, shuffler)

    def shuffle(self, rng: IRandom, shuffler: IDeckShuffler) -> None:
        shuffler.shuffle(self.draw_pile, rng)

    def reshuffle_discard_into_draw(self, rng: IRandom, shuffler: IDeckShuffler) -> None:
        if not self.discard_pile:
            return
        self.draw_pile.extend(self.discard_pile)
        self.discard_pile.clear()
        self.shuffle(rng, shuffler)
