from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Sequence


@dataclass(frozen=True)
class Rank:
    value: int
    label: str


@dataclass(frozen=True)
class Suit:
    label: str


@dataclass(frozen=True)
class Card:
    id: str
    rank: Rank
    suit: Suit


class Hand:
    """Immutable view over the cards the player selected for the current hand."""

    def __init__(self, cards: Sequence[Card]):
        if not cards:
            raise ValueError("hand must contain at least one card")
        self._cards: List[Card] = list(cards)
        self._validate_unique_ids()

    def _validate_unique_ids(self) -> None:
        seen = set()
        for card in self._cards:
            if card.id in seen:
                raise ValueError(f"duplicate card id in hand: {card.id}")
            seen.add(card.id)

    @property
    def cards(self) -> Sequence[Card]:
        return tuple(self._cards)

    def contains_all(self, card_ids: Iterable[str]) -> bool:
        other = set(card_ids)
        return other.issubset({card.id for card in self._cards})

    def __len__(self) -> int:
        return len(self._cards)

    def __iter__(self):
        return iter(self._cards)
