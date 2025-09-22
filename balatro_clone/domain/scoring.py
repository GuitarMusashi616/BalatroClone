from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Protocol

from balatro_clone.domain.card import Hand


@dataclass(frozen=True)
class ScoreBreakdown:
    chips: int
    multiplier: int
    pattern: str
    base_bonus: int
    details: Dict[str, int] = field(default_factory=dict)
    components: List[int] = field(default_factory=list)

    def total(self) -> int:
        return self.chips * self.multiplier


@dataclass(frozen=True)
class PatternMetadata:
    name: str
    multiplier: int
    example: str
    base_bonus: int


class IHandPattern(Protocol):
    def matches(self, hand: Hand) -> bool:
        ...

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        ...

    def metadata(self) -> PatternMetadata:
        ...


class IHandScorer(Protocol):
    def score(self, hand: Hand) -> ScoreBreakdown:
        ...


def _rank_counts(hand: Hand) -> Counter[int]:
    return Counter(card.rank.value for card in hand)


def _sorted_unique_ranks(hand: Hand) -> List[int]:
    return sorted({card.rank.value for card in hand})


def _highest_rank_with_count(counts: Counter[int], target: int) -> int:
    matching = [rank for rank, qty in counts.items() if qty >= target]
    if not matching:
        raise ValueError("no rank meets target count")
    return max(matching)


def _is_consecutive(values: List[int]) -> bool:
    return all(b - a == 1 for a, b in zip(values, values[1:]))


class StraightFlushPattern:
    def matches(self, hand: Hand) -> bool:
        return FlushPattern().matches(hand) and StraightPattern().matches(hand)

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        highest = max(card.rank.value for card in hand)
        chips = 100 + highest
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"straight_flush": highest},
            components=[100, highest],
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Straight Flush",
            multiplier=10,
            example="5♥️ 6♥️ 7♥️ 8♥️ 9♥️",
            base_bonus=100,
        )


class FourOfAKindPattern:
    def matches(self, hand: Hand) -> bool:
        return any(count >= 4 for count in _rank_counts(hand).values())

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        counts = _rank_counts(hand)
        rank = _highest_rank_with_count(counts, 4)
        chips = 80 + rank * 4
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"four_kind": rank},
            components=[80] + [rank] * 4,
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Four of a Kind",
            multiplier=8,
            example="Q♣️ Q♦️ Q♥️ Q♠️ 7♣️",
            base_bonus=80,
        )


class FullHousePattern:
    def matches(self, hand: Hand) -> bool:
        counts = _rank_counts(hand)
        has_three = any(count == 3 for count in counts.values())
        has_pair = any(count == 2 for count in counts.values())
        return has_three and has_pair

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        counts = _rank_counts(hand)
        three_rank = max(rank for rank, qty in counts.items() if qty == 3)
        pair_rank = max(rank for rank, qty in counts.items() if qty == 2)
        chips = 60 + three_rank * 3 + pair_rank * 2
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"full_house_three": three_rank, "full_house_pair": pair_rank},
            components=[60] + [three_rank] * 3 + [pair_rank] * 2,
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Full House",
            multiplier=7,
            example="10♠️ 10♦️ 10♥️ 6♣️ 6♦️",
            base_bonus=60,
        )


class FlushPattern:
    def matches(self, hand: Hand) -> bool:
        suits = {card.suit.label for card in hand}
        return len(hand) >= 5 and len(suits) == 1

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        total = sum(card.rank.value for card in hand)
        chips = 45 + total
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"flush_sum": total},
            components=[45] + [card.rank.value for card in hand],
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Flush",
            multiplier=6,
            example="2♥️ 5♥️ 8♥️ J♥️ K♥️",
            base_bonus=45,
        )


class StraightPattern:
    def matches(self, hand: Hand) -> bool:
        if len(hand) < 5:
            return False
        ranks = _sorted_unique_ranks(hand)
        if len(ranks) != len(hand):
            return False
        return _is_consecutive(ranks)

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        highest = max(card.rank.value for card in hand)
        chips = 40 + highest
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"straight_high": highest},
            components=[40, highest],
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Straight",
            multiplier=5,
            example="5♣️ 6♦️ 7♠️ 8♥️ 9♣️",
            base_bonus=40,
        )


class ThreeOfAKindPattern:
    def matches(self, hand: Hand) -> bool:
        return any(count == 3 for count in _rank_counts(hand).values())

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        counts = _rank_counts(hand)
        rank = max(rank for rank, qty in counts.items() if qty == 3)
        chips = 30 + rank * 3
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"three_kind": rank},
            components=[30] + [rank] * 3,
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Three of a Kind",
            multiplier=4,
            example="8♠️ 8♦️ 8♥️ K♣️ 3♦️",
            base_bonus=30,
        )


class TwoPairPattern:
    def matches(self, hand: Hand) -> bool:
        pairs = [rank for rank, qty in _rank_counts(hand).items() if qty >= 2]
        return len(pairs) >= 2

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        pairs = sorted([rank for rank, qty in _rank_counts(hand).items() if qty >= 2], reverse=True)[:2]
        chips = 20 + sum(rank * 2 for rank in pairs)
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"two_pair_high": pairs[0], "two_pair_low": pairs[1]},
            components=[20] + [pairs[0]] * 2 + [pairs[1]] * 2,
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Two Pair",
            multiplier=3,
            example="J♠️ J♦️ 4♣️ 4♥️ 9♠️",
            base_bonus=20,
        )


class PairPattern:
    def matches(self, hand: Hand) -> bool:
        return any(count >= 2 for count in _rank_counts(hand).values())

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        rank = _highest_rank_with_count(_rank_counts(hand), 2)
        chips = 10 + rank * 2
        meta = self.metadata()
        return ScoreBreakdown(
            chips=chips,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"pair": rank},
            components=[10] + [rank] * 2,
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="Pair",
            multiplier=2,
            example="A♠️ A♥️ 9♦️ 7♣️ 2♦️",
            base_bonus=10,
        )


class HighCardPattern:
    """Fallback poker pattern for any hand."""

    def matches(self, hand: Hand) -> bool:
        return True

    def base_score(self, hand: Hand) -> ScoreBreakdown:
        highest = max(card.rank.value for card in hand)
        meta = self.metadata()
        return ScoreBreakdown(
            chips=highest,
            multiplier=meta.multiplier,
            pattern=meta.name,
            base_bonus=meta.base_bonus,
            details={"high_card": highest},
            components=[highest],
        )

    def metadata(self) -> PatternMetadata:
        return PatternMetadata(
            name="High Card",
            multiplier=1,
            example="A♠️ K♦️ 9♣️ 5♥️ 2♠️",
            base_bonus=0,
        )


class PokerHandScorer:
    def __init__(self, patterns: Iterable[IHandPattern]):
        self._patterns: List[IHandPattern] = list(patterns)
        if not self._patterns:
            raise ValueError("at least one hand pattern is required")

    def score(self, hand: Hand) -> ScoreBreakdown:
        for pattern in self._patterns:
            if pattern.matches(hand):
                return pattern.base_score(hand)
        raise RuntimeError("no pattern matched the hand")
