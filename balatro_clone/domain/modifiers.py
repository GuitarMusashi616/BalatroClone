from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Protocol

from balatro_clone.domain.scoring import ScoreBreakdown

if False:  # pragma: no cover - type checking helper
    from balatro_clone.domain.card import Hand
    from balatro_clone.domain.run import Run


@dataclass(frozen=True)
class ScoreContext:
    run: "Run"
    hand: "Hand"


class IScoreModifier(Protocol):
    def apply(self, breakdown: ScoreBreakdown, context: ScoreContext) -> ScoreBreakdown:
        ...


class ScoreModifierChain:
    def __init__(self, modifiers: Iterable[IScoreModifier]):
        self._modifiers: List[IScoreModifier] = list(modifiers)

    def apply(self, breakdown: ScoreBreakdown, context: ScoreContext) -> ScoreBreakdown:
        result = breakdown
        for modifier in self._modifiers:
            result = modifier.apply(result, context)
        return result
