from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, List, Sequence

from balatro_clone.application.commands import DiscardCards, DrawCards, PlayHand, StartNewRun
from balatro_clone.application.handlers import (
    DiscardCardsHandler,
    DrawCardsHandler,
    PlayHandHandler,
    StartNewRunHandler,
)
from balatro_clone.domain.card import Card
from balatro_clone.domain.scoring import PatternMetadata, ScoreBreakdown
from balatro_clone.ports.interfaces import IDeckRepository, IRunRepository


PrintFn = Callable[[str], None]
InputFn = Callable[[str], str]


@dataclass
class RoundSummary:
    round_number: int
    breakdown: ScoreBreakdown
    running_total: int


SUIT_EMOJIS = {
    "Hearts": "♥️",
    "Diamonds": "♦️",
    "Clubs": "♣️",
    "Spades": "♠️",
}


class CardFormatter:
    def format_card(self, card: Card) -> str:
        suit_symbol = SUIT_EMOJIS.get(card.suit.label, card.suit.label[:1].upper())
        return f"{card.rank.label}{suit_symbol}"

    def format_hand(self, cards: Sequence[Card]) -> str:
        formatted = [self.format_card(card) for card in cards]
        return " ".join(formatted)


class ConsoleGameUI:
    def __init__(
        self,
        start_handler: StartNewRunHandler,
        draw_handler: DrawCardsHandler,
        discard_handler: DiscardCardsHandler,
        play_handler: PlayHandHandler,
        run_repository: IRunRepository,
        deck_repository: IDeckRepository,
        *,
        required_score: int = 80,
        formatter: CardFormatter | None = None,
        input_func: InputFn | None = None,
        output_func: PrintFn | None = None,
        pattern_metadata: Sequence[PatternMetadata] | None = None,
    ):
        self._start_handler = start_handler
        self._draw_handler = draw_handler
        self._discard_handler = discard_handler
        self._play_handler = play_handler
        self._run_repository = run_repository
        self._deck_repository = deck_repository
        self._required_score = required_score
        self._formatter = formatter or CardFormatter()
        self._input = input_func or input
        self._output = output_func or print
        self._pattern_metadata: List[PatternMetadata] = list(pattern_metadata or [])

    def run(self) -> None:
        self._output("=== Balatro Clone: Simple Game ===")
        if self._pattern_metadata:
            self._output("Type 'info' during a round to view scoring patterns, or 'quit'/'exit' to leave.")
        try:
            while True:
                seed = self._prompt_for_seed()
                target = self._prompt_for_required_score()
                result, rounds = self.play_single_game(required_score=target, deck_seed=seed)
                self._render_rounds(rounds)
                self._render_result(result, target)
                if not self._prompt_play_again():
                    self._output("Thanks for playing!")
                    return
        except SystemExit:
            self._output("Exiting game. Goodbye!")

    def play_single_game(self, required_score: int, deck_seed: int) -> tuple[GameEndResult, List[RoundSummary]]:
        self._start_handler.handle(StartNewRun(starting_money=0, deck_seed=deck_seed))
        summaries: List[RoundSummary] = []

        for round_number in range(1, 4):
            breakdown = self._play_round(round_number)
            run = self._run_repository.load()
            summaries.append(RoundSummary(round_number=round_number, breakdown=breakdown, running_total=run.chips))

        final_run = self._run_repository.load()
        won = final_run.chips >= required_score
        return GameEndResult(total_score=final_run.chips, won=won), summaries

    def _play_round(self, round_number: int) -> ScoreBreakdown:
        self._output("")
        self._output(f"-- Round {round_number} --")
        self._draw_handler.handle(DrawCards(count=5))
        run = self._run_repository.load()
        deck = self._deck_repository.load()
        self._output(
            f"Draw pile: {len(deck.draw_pile)} cards | Discard pile: {len(deck.discard_pile)} cards"
        )
        self._output(f"Current hand: {self._format_hand_with_indices(run.hand_cards)}")
        discard_ids = self._prompt_discards(run.hand_cards)
        if discard_ids:
            replacements = self._discard_handler.handle(DiscardCards(card_ids=discard_ids))
            run = self._run_repository.load()
            cards_by_id = {card.id: card for card in run.hand_cards}
            replacement_cards = [
                cards_by_id[card_id]
                for card_id in replacements
                if card_id in cards_by_id
            ]
            replacements_display = (
                ", ".join(self._formatter.format_card(card) for card in replacement_cards)
                if replacement_cards
                else "none"
            )
            self._output(
                f"Discarded {len(discard_ids)} card(s); drew: {replacements_display}"
            )
            self._output(f"Updated hand: {self._format_hand_with_indices(run.hand_cards)}")
        breakdown = self._play_current_hand(run)
        self._output(
            f"Pattern: {breakdown.pattern} (base {breakdown.chips}, x{breakdown.multiplier})"
        )
        components_str = " + ".join(str(value) for value in breakdown.components) if breakdown.components else str(breakdown.chips)
        self._output(
            f"Calculation: ({components_str}) x {breakdown.multiplier} => {breakdown.total()}"
        )
        run = self._run_repository.load()
        self._output(f"Running total: {run.chips}")
        return breakdown

    def _play_current_hand(self, run) -> ScoreBreakdown:
        hand_ids = [card.id for card in run.hand_cards]
        if not hand_ids:
            raise ValueError("hand must contain cards before playing")
        return self._play_handler.handle(PlayHand(card_ids=hand_ids))

    def _prompt_discards(self, cards: Sequence[Card]) -> List[str]:
        prompt = (
            "Enter card numbers to discard separated by spaces (e.g., 1 3). "
            "Press enter to keep all: "
        )
        index_lookup = {str(idx + 1): card.id for idx, card in enumerate(cards)}
        while True:
            response = self._input(prompt).strip()
            if not response:
                return []
            lowered = response.lower()
            if lowered == "info":
                self._render_pattern_info()
                continue
            if lowered in {"quit", "exit"}:
                raise SystemExit
            tokens = response.split()
            unknown = [token for token in tokens if token not in index_lookup]
            if unknown:
                self._output(f"Unknown selections: {', '.join(unknown)}. Try again.")
                continue
            selected = sorted({index_lookup[token] for token in tokens})
            return selected

    def _prompt_for_seed(self) -> int:
        while True:
            response = self._input("Deck seed (press enter for 0): ").strip()
            lowered = response.lower()
            if lowered in {"quit", "exit"}:
                raise SystemExit
            if not response:
                return 0
            if response.isdigit():
                return int(response)
            self._output("Please enter a valid positive integer.")

    def _prompt_for_required_score(self) -> int:
        while True:
            response = self._input(f"Required score (default {self._required_score}): ").strip()
            lowered = response.lower()
            if lowered in {"quit", "exit"}:
                raise SystemExit
            if not response:
                return self._required_score
            try:
                return int(response)
            except ValueError:
                self._output("Please enter a valid integer.")

    def _prompt_play_again(self) -> bool:
        response = self._input("Play again? (y/n): ").strip().lower()
        if response in {"quit", "exit"}:
            raise SystemExit
        return response.startswith("y")

    def _render_rounds(self, summaries: Iterable[RoundSummary]) -> None:
        self._output("")
        self._output("=== Round Summaries ===")
        for summary in summaries:
            self._output(
                f"Round {summary.round_number}: {summary.breakdown.pattern}"
                f" (base {summary.breakdown.chips} x{summary.breakdown.multiplier})"
                f" => {summary.breakdown.total()} (running total {summary.running_total})"
            )

    def _render_result(self, result: GameEndResult, required_score: int) -> None:
        self._output("")
        status = "WIN" if result.won else "LOSE"
        banner = f"*** YOU {status}! ***"
        self._output(banner)
        if result.won:
            self._output("Congratulations!")
        else:
            self._output("Better luck next time.")
        self._output(f"Total score: {result.total_score} (required {required_score})")

    def _render_pattern_info(self) -> None:
        if not self._pattern_metadata:
            self._output("Pattern information unavailable.")
            return
        self._output("")
        self._output("=== Pattern Info ===")
        for meta in self._pattern_metadata:
            self._output(
                f"{meta.name}: {meta.example} (+{meta.base_bonus}, x{meta.multiplier})"
            )
        self._output("")

    def _format_hand_with_indices(self, cards: Sequence[Card]) -> str:
        return " ".join(
            f"{self._formatter.format_card(card)}({idx + 1})" for idx, card in enumerate(cards)
        )


@dataclass(frozen=True)
class GameEndResult:
    total_score: int
    won: bool
