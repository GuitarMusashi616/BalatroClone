from __future__ import annotations

from dataclasses import dataclass

from balatro_clone.domain.deck import Deck
from balatro_clone.domain.run import Run


@dataclass
class Game:
    run: Run
    deck: Deck
    state: str = "Menu"

    def start(self) -> None:
        self.state = "Deal"
