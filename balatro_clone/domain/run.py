from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from balatro_clone.domain.card import Card, Hand
from balatro_clone.domain.scoring import ScoreBreakdown


@dataclass
class Run:
    money: int
    chips: int = 0
    active_jokers: List[str] = field(default_factory=list)
    _hand_cards: List[Card] = field(default_factory=list, repr=False)

    def set_hand(self, cards: List[Card]) -> None:
        self._hand_cards = list(cards)

    @property
    def hand_cards(self) -> List[Card]:
        return list(self._hand_cards)

    def add_to_hand(self, cards: List[Card]) -> None:
        self._hand_cards.extend(cards)

    def discard_cards(self, card_ids: List[str]) -> List[Card]:
        if not card_ids:
            return []
        card_by_id: Dict[str, Card] = {card.id: card for card in self._hand_cards}
        missing = [cid for cid in card_ids if cid not in card_by_id]
        if missing:
            raise ValueError(f"card id not in current hand: {missing[0]}")
        to_discard = [card_by_id[cid] for cid in card_ids]
        self._hand_cards = [card for card in self._hand_cards if card.id not in card_ids]
        return to_discard

    def consume_hand(self, selected_ids: List[str]) -> Hand:
        card_by_id: Dict[str, Card] = {card.id: card for card in self._hand_cards}
        try:
            selected = [card_by_id[cid] for cid in selected_ids]
        except KeyError as error:
            raise ValueError(f"card id not in current hand: {error.args[0]}") from error
        self._hand_cards = [card for card in self._hand_cards if card.id not in selected_ids]
        return Hand(selected)

    def apply_score(self, breakdown: ScoreBreakdown) -> None:
        total = breakdown.total()
        self.chips += total
        self.money += total
