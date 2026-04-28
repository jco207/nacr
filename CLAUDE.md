# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This repository contains two things:

1. **`nacr.bas`** — the original source for *North Atlantic Convoy Raider* (v2.6, 1981), a naval combat game written in Atari BASIC. The player commands the German battleship *Bismarck* against a British fleet in the North Atlantic.
2. **A complete Python port** (`nacr.py` + supporting modules) that faithfully recreates the original game logic as a modern terminal application.

## Running the Python port

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt   # installs pytest + pytest-bdd
python nacr.py                    # normal play
python nacr.py -debug             # adds a ship position table each turn
```

## Running tests

74 Gherkin scenarios covering all pure-logic functions. Runs in ~0.1 s.

```bash
pytest tests/                              # full suite
pytest tests/step_defs/test_movement.py   # one module only
pytest -k "effective_speed"               # one scenario by keyword
pytest -v                                 # verbose (shows Gherkin names)
```

Feature files are in `tests/features/` and step definitions in `tests/step_defs/`, matched by name (e.g. `movement.feature` ↔ `test_movement.py`). `tests/conftest.py` seeds `random(0)` before constructing a 4-ship `GameState`; individual step definitions then overwrite exactly the fields they need. Never mock `GameState.__init__` — just overwrite fields after construction.

## Python module architecture

`GameState` (defined in `nacr.py`) is the single shared state object. Every module receives it as a parameter — nothing is global. Key per-ship arrays (index 0 = Bismarck, 1–B = British fleet):

| Attribute | Meaning |
|-----------|---------|
| `T[k]` | turrets remaining |
| `G[k]` | gun power |
| `S[k]` | speed (knots) |
| `P[k]` | hull (max damage capacity) |
| `D[k]` | accumulated damage |
| `F[k]` | fuel (days) |
| `X[k]`, `Y[k]` | position on 12×12 grid |
| `A[k]` | heading (radians, math convention) |
| `SI[k]` | visible to player this turn |

Convoy state lives in parallel arrays `C1[]` (Y) and `C2[]` (X), plus `spy_convoys` (a set of snapshot positions).

`num_ships` (4–9) sets `state.B`; active British ships are indices `1..B` drawn in order from `SHIP_SPECS`. Ships 2, 4, and 9 (Hood, King George V, Renown) always spawn at the same position as the preceding ship. Victorious (index 3) and Ark Royal (index 8) are carriers with 0 turrets/gun power — they cannot fire but extend detection range.

`T4` is the turn length in minutes (default 30). Detection or combat can shorten it mid-turn by writing a smaller value; `advance_time()` uses the final `T4` to roll minutes into hours/days.

`S0` is a tri-state shadow counter: `-1` = never spotted, `0` = shadow just broken (PBY patrol may resume next turn), `>0` = turns continuously shadowed. Swordfish attacks only trigger when `S0 > 3` and it is daytime.

### Module responsibilities

- **`data.py`** — pure constants: grid size `N=12`, convoy count `C=9`, `PORT_ROWS`, `PI`, and `SHIP_SPECS` list.
- **`display.py`** — all terminal I/O: `render()` draws the 12×12 map + HUD; `prompt_heading()` reads a compass bearing with a configurable timeout using `select`/`msvcrt`; `prompt_target()` matches a name prefix to a ship index.
- **`movement.py`** — physics: `effective_speed()`, `advance_time()` (rolls minutes→hours→days), `move_ships()` (moves ships, bounces off walls, detects port escape), `ai_headings()` (intercept course calculation).
- **`events.py`** — game events each turn: `visibility_range()` + `update_visibility()`, `detection_check()`, `convoy_events()`, `weather_update()`, `shadow_update()`, `swordfish_attack()`.
- **`combat.py`** — `_fire()` (single ship fires at a target, returns event strings including sentinels `'BISMARCK_SUNK'` and `'SHIP_SUNK:<index>'`) and `run_combat()` (full round, prompts player for a target).
- **`nacr.py`** — `GameState.__init__`, `check_fuel_loss()`, `game_over()` (scoring), and the main game loop in `main()`.

### Key cross-module invariants

**Coordinate system:** X = column (1–12, left→right), Y = row (1–12, top→bottom). Bismarck starts at X=12, Y=1. Heading is stored as a math-convention radian angle; compass bearing converts as `A = (360 − bearing) × π/180`.

**Visibility / detection distance:** `D = 10000 × (dx² + dy²)`. Visible when `D ≤ SW`, where:
```python
s1 = sgn(WW) − int(night)   # WW: −1=foggy, 0=hazy, 1+=clear
SW = {−2: 1, −1: 100, 0: 2500, 1: 10000}[s1]
```
Carriers multiply their detection radius by 3 (i.e., divide D by 9) during daytime non-fog conditions.

**Effective speed after damage:**
```python
speed_eff = S[k] * (1 − (D[k] / P[k]) ** 2)
```

**Port escape:** Bismarck escapes when she exits the right wall (`X ≥ N + 0.5`) and her Y matches a row in `PORT_ROWS = [1, 7, 9, 12]`.

**Scoring sentinels:** `_fire()` returns plain strings for display and two special sentinel strings (`'BISMARCK_SUNK'`, `'SHIP_SUNK:<idx>'`) that `run_combat()` intercepts before passing other strings to `display.message()`.

## Atari BASIC source

`nacr.bas` uses `CHR$(155)` (ATASCII `0x9b`) as line endings; `nacr-newline.bas` uses CR (`0x0d`). Each logical line begins with its line number. Running requires an Atari emulator (e.g. Altirra) or real hardware with Atari BASIC. The BASIC line-number map is documented in `README.md`.
