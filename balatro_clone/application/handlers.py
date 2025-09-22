from __future__ import annotations

from typing import Callable, Iterable, List, Optional

from balatro_clone.application.commands import (
    DiscardCards,
    DrawCards,
    PlayHand,
    StartNewRun,
)
from balatro_clone.domain.card import Hand
from balatro_clone.domain.deck import Deck
from balatro_clone.domain.events import HandScoredEvent
from balatro_clone.domain.modifiers import IScoreModifier, ScoreContext
from balatro_clone.domain.run import Run
from balatro_clone.domain.scoring import IHandScorer, ScoreBreakdown
from balatro_clone.ports.interfaces import (
    ICardFactory,
    IDeckRepository,
    IDeckShuffler,
    IEventBus,
    IMetrics,
    IRandom,
    IRunRepository,
)


class StartNewRunHandler:
    def __init__(
        self,
        run_repository: IRunRepository,
        deck_repository: IDeckRepository,
        card_factory: ICardFactory,
        rng: IRandom,
        shuffler: IDeckShuffler,
        rng_factory: Optional[Callable[[int], IRandom]] = None,
    ):
        self._run_repository = run_repository
        self._deck_repository = deck_repository
        self._card_factory = card_factory
        self._rng = rng
        self._shuffler = shuffler
        self._rng_factory = rng_factory

    def handle(self, command: StartNewRun) -> Run:
        cards = list(self._card_factory.create_deck(command.deck_seed))
        deck = Deck(draw_pile=cards)
        shuffle_rng = (
            self._rng_factory(command.deck_seed)
            if self._rng_factory is not None
            else self._rng
        )
        deck.shuffle(shuffle_rng, self._shuffler)
        run = Run(money=command.starting_money)
        self._deck_repository.save(deck)
        self._run_repository.save(run)
        return run


class DrawCardsHandler:
    def __init__(self, run_repository: IRunRepository, deck_repository: IDeckRepository):
        self._run_repository = run_repository
        self._deck_repository = deck_repository

    def handle(self, command: DrawCards) -> List[str]:
        deck = self._deck_repository.load()
        run = self._run_repository.load()
        cards = deck.draw(command.count)
        run.set_hand(cards)
        self._deck_repository.save(deck)
        self._run_repository.save(run)
        return [card.id for card in cards]


class DiscardCardsHandler:
    def __init__(self, run_repository: IRunRepository, deck_repository: IDeckRepository):
        self._run_repository = run_repository
        self._deck_repository = deck_repository

    def handle(self, command: DiscardCards) -> List[str]:
        run = self._run_repository.load()
        deck = self._deck_repository.load()
        discarded_cards = run.discard_cards(command.card_ids)
        deck.discard(discarded_cards)
        replacement = deck.draw(len(discarded_cards)) if discarded_cards else []
        if replacement:
            run.add_to_hand(replacement)
        self._run_repository.save(run)
        self._deck_repository.save(deck)
        return [card.id for card in replacement]


class PlayHandHandler:
    def __init__(
        self,
        run_repository: IRunRepository,
        deck_repository: IDeckRepository,
        scorer: IHandScorer,
        modifier: IScoreModifier,
        event_bus: IEventBus,
        metrics: IMetrics | None = None,
    ):
        self._run_repository = run_repository
        self._deck_repository = deck_repository
        self._scorer = scorer
        self._modifier = modifier
        self._event_bus = event_bus
        self._metrics = metrics

    def handle(self, command: PlayHand) -> ScoreBreakdown:
        if not command.card_ids:
            raise ValueError("at least one card must be selected")
        run = self._run_repository.load()
        deck = self._deck_repository.load()
        hand = run.consume_hand(command.card_ids)
        breakdown = self._scorer.score(hand)
        context = ScoreContext(run=run, hand=hand)
        final_breakdown = self._modifier.apply(breakdown, context)
        run.apply_score(final_breakdown)
        deck.discard(list(hand))
        self._run_repository.save(run)
        self._deck_repository.save(deck)
        event = HandScoredEvent(hand=hand, breakdown=final_breakdown)
        self._event_bus.publish(event)
        if self._metrics is not None:
            self._metrics.count("hands.played")
        return final_breakdown
