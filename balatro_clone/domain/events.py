from __future__ import annotations

from dataclasses import dataclass

from balatro_clone.domain.card import Hand
from balatro_clone.domain.scoring import ScoreBreakdown


class DomainEvent:
    """Base type for domain events."""


@dataclass(frozen=True)
class HandScoredEvent(DomainEvent):
    hand: Hand
    breakdown: ScoreBreakdown
