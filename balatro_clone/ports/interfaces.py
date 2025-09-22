from __future__ import annotations

from typing import Callable, Iterable, List, Protocol, Sequence

if False:  # pragma: no cover
    from balatro_clone.domain.card import Card
    from balatro_clone.domain.deck import Deck
    from balatro_clone.domain.events import DomainEvent
    from balatro_clone.domain.game import Game
    from balatro_clone.domain.run import Run


class IRandom(Protocol):
    def next_int(self, max_inclusive: int) -> int:
        ...

    def shuffle(self, items: List[object]) -> None:
        ...


class IClock(Protocol):
    def now(self):
        ...


class IMetrics(Protocol):
    def count(self, name: str, value: int = 1) -> None:
        ...


class IEventBus(Protocol):
    def publish(self, event: "DomainEvent") -> None:
        ...

    def subscribe(self, handler: Callable[["DomainEvent"], None]) -> None:
        ...


class IDeckShuffler(Protocol):
    def shuffle(self, cards: List["Card"], rng: IRandom) -> None:
        ...


class IGameRepository(Protocol):
    def load(self) -> "Game":
        ...

    def save(self, game: "Game") -> None:
        ...


class IRunRepository(Protocol):
    def load(self) -> "Run":
        ...

    def save(self, run: "Run") -> None:
        ...


class IDeckRepository(Protocol):
    def load(self) -> "Deck":
        ...

    def save(self, deck: "Deck") -> None:
        ...


class ICardFactory(Protocol):
    def create_deck(self, seed: int) -> Sequence["Card"]:
        ...


class IJokerFactory(Protocol):
    def create(self, identifier: str):
        ...
