from collections import deque

from balatro_clone.adapters.config import build_default_container
from balatro_clone.domain.card import Card, Rank, Suit
from balatro_clone.ui.console import CardFormatter, ConsoleGameUI


def make_input(responses):
    queue = deque(responses)

    def _inner(_prompt: str) -> str:
        if not queue:
            raise AssertionError("No more input responses available")
        return queue.popleft()

    return _inner


def capture_output(store):
    def _inner(message: str) -> None:
        store.append(message)

    return _inner


def test_card_formatter_formats_card_and_hand():
    card = Card(id="test", rank=Rank(value=11, label="J"), suit=Suit(label="Hearts"))
    formatter = CardFormatter()
    assert formatter.format_card(card) == "J♥️"

    hand = [
        card,
        Card(id="test2", rank=Rank(value=4, label="4"), suit=Suit(label="Spades")),
    ]
    formatted_hand = formatter.format_hand(hand)
    assert formatted_hand == "J♥️ 4♠️"


def test_console_game_ui_single_game_returns_summary():
    container = build_default_container(seed=9)
    outputs: list[str] = []
    ui = ConsoleGameUI(
        start_handler=container.start_new_run,
        draw_handler=container.draw_cards,
        discard_handler=container.discard_cards,
        play_handler=container.play_hand,
        run_repository=container.run_repository,
        deck_repository=container.deck_repository,
        input_func=make_input(["", "", ""]),
        output_func=capture_output(outputs),
        pattern_metadata=container.pattern_metadata,
    )

    result, rounds = ui.play_single_game(required_score=0, deck_seed=0)

    assert len(rounds) == 3
    assert result.total_score == container.run_repository.load().chips
    assert outputs  # ensure UI produced output
    assert any("Calculation:" in line for line in outputs)


def test_info_command_outputs_pattern_details():
    container = build_default_container(seed=11)
    outputs: list[str] = []
    ui = ConsoleGameUI(
        start_handler=container.start_new_run,
        draw_handler=container.draw_cards,
        discard_handler=container.discard_cards,
        play_handler=container.play_hand,
        run_repository=container.run_repository,
        deck_repository=container.deck_repository,
        input_func=make_input(["info", "", "", "", "", ""]),
        output_func=capture_output(outputs),
        pattern_metadata=container.pattern_metadata,
    )

    ui.play_single_game(required_score=0, deck_seed=0)

    info_lines = [line for line in outputs if line.startswith("=== Pattern Info ===")]
    assert info_lines, "Expected pattern info header in output"
    assert any("(+" in line for line in outputs if line)
