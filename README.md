# Balatro Clone (Vibecoded Edition)

This project is a vibecoded, SOLID-driven exploration of a Balatro-style card game. It models a three-round “walking skeleton” of the core gameplay loop while keeping the architecture clean, testable, and adapter-friendly.

## Highlights

- **SOLID + Dependency Injection**: The domain layer is pure and composed of small abstractions (`IHandPattern`, `IScoreModifier`, repositories, etc.). Application services receive their collaborators by constructor injection, making the system easy to extend or swap out.
- **Deterministic Domain**: Scoring patterns expose explicit pattern metadata and score components, so the CLI can show players exactly how their hand totals were computed.
- **Hexagonal Architecture**: Domain, application, and adapter layers are separated. Swapping to another UI or persistence layer only touches the adapters.
- **Emoji-first CLI**: The interactive console UI lets you draw, discard by index, inspect scoring patterns (`info`), or quit (`quit`/`exit`).
- **Seeds & Shuffling**: Each game run can be seeded for deterministic card order while keeping runs independent.
- **Comprehensive Tests**: Pytest coverage spans domain logic, application handlers, system walkthroughs, and the CLI façade.

## Project Structure

```
balatro_clone/
  adapters/      # In-memory repositories, RNG, wiring helpers
  application/   # Command handlers, simple game orchestration
  domain/        # Entities, scoring patterns, deck/run logic
  ui/            # Console UI facade
Tests/           # Domain, application, system, and UI tests
```

`main.py` wires the default DI container (`build_default_container`) into the console UI. The walking skeleton plays three rounds, applies scoring patterns, and tracks whether you beat the requested target score.

## Getting Started

1. Ensure Python 3.9+ is available (conda env `hw4` works great).
2. Install dependencies (none required beyond the standard library for the skeleton).
3. Run tests:

   ```bash
   python -m pytest
   ```

4. Launch the CLI:

   ```bash
   python main.py
   ```

Use numeric indexes to discard cards, type `info` for pattern breakdowns, and `quit` / `exit` to leave the game.

## Extending the Vibes

- Add more pattern effects, jokers, or modifiers by implementing additional `IHandPattern`/`IScoreModifier` classes and wiring them into the DI container.
- Replace the CLI with a GUI or web adapter by consuming the same application services.
- Persist runs by creating port implementations for the repositories.

The codebase keeps vibecoding energy high while staying disciplined with SOLID and DI so future features slot in cleanly.
