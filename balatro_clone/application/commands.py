from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class StartNewRun:
    starting_money: int = 0
    deck_seed: int = 0


@dataclass(frozen=True)
class DrawCards:
    count: int


@dataclass(frozen=True)
class DiscardCards:
    card_ids: List[str]


@dataclass(frozen=True)
class PlayHand:
    card_ids: List[str]
