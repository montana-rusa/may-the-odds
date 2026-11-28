# Project Architecture

## Overview

`may-the-odds` is a terminal-based Hunger Games simulator. The project keeps
tribute data in JSON, presents the reaping with Rich, and starts the game
through a small engine. The current implemented game phase is the bloodbath.

## Repository layout

```text
.
├── data/
│   ├── bloodbath_messages.json
│   └── tributes.json
├── docs/
│   └── architecture.md
├── scripts/
│   └── build.py
├── src/
│   ├── engine/
│   │   ├── bloodbath.py
│   │   ├── game.py
│   │   └── phases.py
│   ├── factories/
│   │   └── tribute_factory.py
│   ├── models/
│   │   ├── arena.py
│   │   └── tribute.py
│   ├── main.py
│   ├── __pycache__/
│   │   └── *.pyc
│   └── may_the_odds.egg-info/
│       ├── PKG-INFO
│       ├── SOURCES.txt
│       ├── dependency_links.txt
│       ├── requires.txt
│       └── top_level.txt
├── tests/
├── LICENSE
├── README.md
├── pyproject.toml
└── uv.lock
```

The `__pycache__` directory contains Python bytecode cache files; these are
generated artifacts, not application source. `tests/` is the configured test
location, but no test files are currently tracked.

## Application structure

### Entry point and game flow

- `src/main.py` is the command-line entry point. It reads `data/tributes.json`,
  chooses the player's tribute, displays the tribute roster and prompts the
  player to start. It then creates a `Game` and calls `start_game`.
- `src/engine/game.py` creates the `Arena`, prepares the Rich console, and
  starts the bloodbath.
- `src/engine/bloodbath.py` initializes tribute state and arena positions,
  prompts the player to run or fight, and resolves bloodbath movement and
  fights. It selects a random narration template from
  `data/bloodbath_messages.json` for each run or fight.
- `src/engine/phases.py` is currently empty. It is not yet part of the
  implemented game flow.

The runtime currently uses dictionaries loaded from JSON for tributes. The
model classes are defined separately and are not used by the entry point's
JSON-loading path.

### Models and data generation

- `src/models/tribute.py` defines a `Tribute` object with identity, district,
  attributes, and game-state fields.
- `src/models/arena.py` defines a 5-by-5 arena map and its center position.
- `src/factories/tribute_factory.py` creates randomized tribute records using
  Faker and writes them to `data/tributes.json`. Running this module performs
  generation and writing; the runtime does not call the factory automatically.
- `data/tributes.json` contains the roster consumed by `src/main.py`. Each
  record includes identity and stats as well as mutable game fields such as
  `alive`, `weapon`, and `position`.
- `data/bloodbath_messages.json` stores the narration templates for running
  and fighting during the bloodbath. Templates can use fields such as
  `{winner_subject}`, `{loser_object}`, `{tribute_possessive}`, `*_be`, and
  `*_verb_s`. The player's forms use second person; other tributes use
  `he`/`him`/`his` or `she`/`her`/`her`, with matching verb forms.

### Build and distribution metadata

- `scripts/build.py` is the build-script location referenced by the README;
  it is currently empty.
- `src/may_the_odds.egg-info/` contains setuptools package metadata generated
  for the project:
  - `PKG-INFO` records package name, version, Python requirement, and
    dependencies.
  - `SOURCES.txt` lists files included in package source metadata.
  - `dependency_links.txt` contains dependency-link metadata.
  - `requires.txt` records runtime and optional development dependencies.
  - `top_level.txt` lists top-level package/module names.

## Root-level files

- `README.md` gives the project summary and quick-start commands.
- `pyproject.toml` configures the setuptools build, project metadata,
  dependencies, optional development tools, Ruff, and pytest's `tests/`
  directory.
- `uv.lock` pins the resolved Python dependency versions for reproducible
  environments managed with `uv`.
- `LICENSE` contains the Apache License 2.0 terms.

## Typical runtime path

1. Run `uv run src/main.py`.
2. `src/main.py` reads the roster from `data/tributes.json` and presents the
   reaping.
3. After the player confirms, `Game.start_game` initializes the arena and
   delegates the first game phase to `run_bloodbath`.
4. The bloodbath updates tribute dictionaries and arena occupancy while
   printing events to the terminal.
