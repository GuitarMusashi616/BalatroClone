from __future__ import annotations

import sys

from balatro_clone.adapters.config import build_default_container
from balatro_clone.ui.console import ConsoleGameUI


def main() -> None:
    _ensure_utf8_output()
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


def _ensure_utf8_output() -> None:
    for stream_name in ("stdout", "stderr"):
        stream = getattr(sys, stream_name, None)
        if stream is not None and hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (AttributeError, ValueError):
                # On some embedded interpreters the stream may not support reconfigure.
                pass


if __name__ == "__main__":
    main()
