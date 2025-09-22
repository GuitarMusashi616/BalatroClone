from __future__ import annotations

from dataclasses import dataclass
from typing import List

from balatro_clone.adapters.in_memory import (
    DefaultCardFactory,
    FakeRandom,
    FisherYatesShuffler,
    InMemoryDeckRepository,
    InMemoryEventBus,
    InMemoryMetrics,
    InMemoryRunRepository,
)
from balatro_clone.application.handlers import (
    DiscardCardsHandler,
    DrawCardsHandler,
    PlayHandHandler,
    StartNewRunHandler,
)
from balatro_clone.application.simple_game import SimpleGameService
from balatro_clone.domain.modifiers import ScoreModifierChain
from balatro_clone.domain.scoring import (
    HighCardPattern,
    PairPattern,
    PokerHandScorer,
    StraightFlushPattern,
    StraightPattern,
    ThreeOfAKindPattern,
    TwoPairPattern,
    FlushPattern,
    FourOfAKindPattern,
    FullHousePattern,
    PatternMetadata,
)


@dataclass
class ServiceContainer:
    start_new_run: StartNewRunHandler
    draw_cards: DrawCardsHandler
    discard_cards: DiscardCardsHandler
    play_hand: PlayHandHandler
    simple_game: SimpleGameService
    pattern_metadata: List[PatternMetadata]
    run_repository: InMemoryRunRepository
    deck_repository: InMemoryDeckRepository
    event_bus: InMemoryEventBus
    metrics: InMemoryMetrics


def build_default_container(seed: int = 0) -> ServiceContainer:
    run_repo = InMemoryRunRepository()
    deck_repo = InMemoryDeckRepository()
    event_bus = InMemoryEventBus()
    metrics = InMemoryMetrics()

    card_factory = DefaultCardFactory()
    base_rng = FakeRandom(seed)
    shuffler = FisherYatesShuffler()
    patterns = [
        StraightFlushPattern(),
        FourOfAKindPattern(),
        FullHousePattern(),
        FlushPattern(),
        StraightPattern(),
        ThreeOfAKindPattern(),
        TwoPairPattern(),
        PairPattern(),
        HighCardPattern(),
    ]
    scorer = PokerHandScorer(patterns=patterns)
    pattern_metadata: List[PatternMetadata] = [pattern.metadata() for pattern in patterns]
    modifier_chain = ScoreModifierChain(modifiers=[])

    def rng_factory(run_seed: int) -> FakeRandom:
        return FakeRandom(run_seed if run_seed != 0 else seed)

    start_new_run = StartNewRunHandler(
        run_repository=run_repo,
        deck_repository=deck_repo,
        card_factory=card_factory,
        rng=base_rng,
        shuffler=shuffler,
        rng_factory=rng_factory,
    )
    draw_cards = DrawCardsHandler(run_repository=run_repo, deck_repository=deck_repo)
    discard_cards = DiscardCardsHandler(run_repository=run_repo, deck_repository=deck_repo)
    play_hand = PlayHandHandler(
        run_repository=run_repo,
        deck_repository=deck_repo,
        scorer=scorer,
        modifier=modifier_chain,
        event_bus=event_bus,
        metrics=metrics,
    )
    simple_game = SimpleGameService(
        start_handler=start_new_run,
        draw_handler=draw_cards,
        discard_handler=discard_cards,
        play_handler=play_hand,
        run_repository=run_repo,
    )

    return ServiceContainer(
        start_new_run=start_new_run,
        draw_cards=draw_cards,
        discard_cards=discard_cards,
        play_hand=play_hand,
        simple_game=simple_game,
        pattern_metadata=pattern_metadata,
        run_repository=run_repo,
        deck_repository=deck_repo,
        event_bus=event_bus,
        metrics=metrics,
    )
