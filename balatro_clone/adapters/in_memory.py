from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Dict, Iterable, List, Optional, Sequence

from balatro_clone.domain.card import Card, Rank, Suit
from balatro_clone.domain.deck import Deck
from balatro_clone.domain.events import DomainEvent
from balatro_clone.domain.game import Game
from balatro_clone.domain.run import Run
from balatro_clone.ports.interfaces import (
    ICardFactory,
    IDeckRepository,
    IDeckShuffler,
    IEventBus,
    IGameRepository,
    IMetrics,
    IRandom,
    IRunRepository,
)


class InMemoryRunRepository(IRunRepository):
    def __init__(self):
        self._run: Optional[Run] = None

    def load(self) -> Run:
        if self._run is None:
            raise ValueError("run not initialised")
        return self._run

    def save(self, run: Run) -> None:
        self._run = run


class InMemoryDeckRepository(IDeckRepository):
    def __init__(self):
        self._deck: Optional[Deck] = None

    def load(self) -> Deck:
        if self._deck is None:
            raise ValueError("deck not initialised")
        return self._deck

    def save(self, deck: Deck) -> None:
        self._deck = deck


class InMemoryGameRepository(IGameRepository):
    def __init__(self):
        self._game: Optional[Game] = None

    def load(self) -> Game:
        if self._game is None:
            raise ValueError("game not initialised")
        return self._game

    def save(self, game: Game) -> None:
        self._game = game


class InMemoryEventBus(IEventBus):
    def __init__(self):
        self._handlers: List[Callable[[DomainEvent], None]] = []
        self.dispatched: List[DomainEvent] = []

    def publish(self, event: DomainEvent) -> None:
        self.dispatched.append(event)
        for handler in list(self._handlers):
            handler(event)

    def subscribe(self, handler: Callable[[DomainEvent], None]) -> None:
        self._handlers.append(handler)


class FakeRandom(IRandom):
    def __init__(self, seed: int):
        self._random = random.Random(seed)

    def next_int(self, max_inclusive: int) -> int:
        return self._random.randint(0, max_inclusive)

    def shuffle(self, items: List[object]) -> None:
        self._random.shuffle(items)


class FisherYatesShuffler(IDeckShuffler):
    def shuffle(self, cards: List[Card], rng: IRandom) -> None:
        for i in range(len(cards) - 1, 0, -1):
            j = rng.next_int(i)
            cards[i], cards[j] = cards[j], cards[i]


class InMemoryMetrics(IMetrics):
    def __init__(self):
        self.counts: Dict[str, int] = {}

    def count(self, name: str, value: int = 1) -> None:
        self.counts[name] = self.counts.get(name, 0) + value


class DefaultCardFactory(ICardFactory):
    RANKS: Sequence[Rank] = tuple(
        Rank(value=value, label=label)
        for value, label in (
            (2, "2"),
            (3, "3"),
            (4, "4"),
            (5, "5"),
            (6, "6"),
            (7, "7"),
            (8, "8"),
            (9, "9"),
            (10, "10"),
            (11, "J"),
            (12, "Q"),
            (13, "K"),
            (14, "A"),
        )
    )
    SUITS: Sequence[Suit] = tuple(
        Suit(label=label) for label in ("Hearts", "Diamonds", "Clubs", "Spades")
    )

    def create_deck(self, seed: int) -> Sequence[Card]:
        cards: List[Card] = []
        counter = 0
        for suit in self.SUITS:
            for rank in self.RANKS:
                identifier = f"{seed}-{suit.label}-{rank.label}-{counter}"
                counter += 1
                cards.append(Card(id=identifier, rank=rank, suit=suit))
        return cards
