from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Sequence

from balatro_clone.application.commands import (
    DiscardCards,
    DrawCards,
    PlayHand,
    StartNewRun,
)
from balatro_clone.application.handlers import (
    DiscardCardsHandler,
    DrawCardsHandler,
    PlayHandHandler,
    StartNewRunHandler,
)
from balatro_clone.domain.card import Card
from balatro_clone.ports.interfaces import IRunRepository


DiscardStrategy = Callable[[Sequence[Card]], List[str]]


@dataclass
class GameResult:
    total_score: int
    won: bool


class SimpleGameService:
    """Runs a deterministic three-round game loop for testing purposes."""

    def __init__(
        self,
        start_handler: StartNewRunHandler,
        draw_handler: DrawCardsHandler,
        discard_handler: DiscardCardsHandler,
        play_handler: PlayHandHandler,
        run_repository: IRunRepository,
    ):
        self._start_handler = start_handler
        self._draw_handler = draw_handler
        self._discard_handler = discard_handler
        self._play_handler = play_handler
        self._run_repository = run_repository

    def run_three_round_game(
        self,
        start_command: StartNewRun,
        required_score: int,
        discard_strategy: DiscardStrategy | None = None,
    ) -> GameResult:
        self._start_handler.handle(start_command)
        for _ in range(3):
            self._draw_handler.handle(DrawCards(count=5))
            run = self._run_repository.load()
            if discard_strategy is not None:
                discard_ids = discard_strategy(run.hand_cards)
                if discard_ids:
                    self._discard_handler.handle(DiscardCards(card_ids=discard_ids))
                    run = self._run_repository.load()
            hand_ids = [card.id for card in run.hand_cards]
            if not hand_ids:
                raise ValueError("hand must contain cards before play")
            self._play_handler.handle(PlayHand(card_ids=hand_ids))
        final_run = self._run_repository.load()
        total = final_run.chips
        won = total >= required_score
        return GameResult(total_score=total, won=won)
