from balatro_clone.adapters.config import build_default_container
from balatro_clone.ui.console import ConsoleGameUI


def main() -> None:
    container = build_default_container(seed=123)
    ui = ConsoleGameUI(
        start_handler=container.start_new_run,
        draw_handler=container.draw_cards,
        discard_handler=container.discard_cards,
        play_handler=container.play_hand,
        run_repository=container.run_repository,
        deck_repository=container.deck_repository,
        pattern_metadata=container.pattern_metadata,
    )
    ui.run()


if __name__ == "__main__":
    main()
