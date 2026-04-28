# North Atlantic Convoy Raider

A faithful Python port of the 1981 Atari BASIC game **North Atlantic Convoy Raider** (v2.6, G.B., Microcomputer Games Inc.).

You command the German battleship *Bismarck* in May 1941. Your goal: intercept Allied convoys, survive, and either sink the British fleet or escape to port.

---

## Running the game

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python nacr.py
```

Add `-debug` to show the ship position/distance table each turn:

```bash
python nacr.py -debug
```

Game logic uses Python stdlib only (`math`, `random`, `sys`, `select`/`msvcrt`). `requirements.txt` adds `pytest` and `pytest-bdd` for the test suite.

## Testing

Tests are written in Gherkin (BDD) format using `pytest-bdd`. 74 scenarios cover all pure-logic functions across every module.

```bash
pytest tests/                              # full suite (~0.1 s)
pytest tests/step_defs/test_movement.py   # one module
pytest -k "effective_speed"               # one scenario by keyword
pytest -v                                 # verbose — shows Gherkin scenario names
```

Feature files live in `tests/features/`; step definitions in `tests/step_defs/`. `tests/conftest.py` provides a seeded `GameState` fixture so all scenarios are deterministic.

---

## Repository files

| File | Description |
|---|---|
| `nacr.py` | Entry point and main game loop |
| `data.py` | Ship specs, grid constants, port rows |
| `display.py` | Map renderer, HUD, player prompts |
| `combat.py` | `_fire()`, `run_combat()` |
| `events.py` | Visibility, detection, convoys, weather, Swordfish attacks |
| `movement.py` | Ship movement, AI headings, time advancement |
| `nacr.bas` | Original Atari BASIC source (ATASCII `0x9b` line endings) |
| `nacr-newline.bas` | Same source with classic Mac CR (`0x0d`) line endings |
| `atari_basic_manual.txt` | Atari 400/800 BASIC reference manual (text) |
| `atari_basic_reference_manual.pdf` | Atari BASIC reference manual (PDF) |
| `requirements.txt` | `pytest` + `pytest-bdd` (game logic itself uses stdlib only) |
| `tests/features/` | Gherkin `.feature` files (one per module) |
| `tests/step_defs/` | pytest-bdd step definitions |
| `tests/conftest.py` | Shared `GameState` fixture (seeded for determinism) |

---

## Gameplay

At the start you choose how many British ships to face (4–9). The British fleet is drawn from:

| # | Name | Turrets | Gun | Speed (kts) | Hull |
|---|---|---|---|---|---|
| 1 | Prince of Wales | 2 | 20 | 29.2 | 80 |
| 2 | Hood | 4 | 20 | 31.07 | 30 |
| 3 | Victorious (carrier) | — | — | 30.5 | 15 |
| 4 | King George V | 3 | 22 | 29.2 | 80 |
| 5 | Repulse | 3 | 20 | 29.0 | 25 |
| 6 | Rodney | 3 | 30 | 23.8 | 75 |
| 7 | Ramillies | 4 | 20 | 21.5 | 65 |
| 8 | Ark Royal (carrier) | — | — | 30.75 | 15 |
| 9 | Renown | 3 | 20 | 29.0 | 25 |

Carriers (Victorious, Ark Royal) have no guns but extend British detection range and launch Swordfish torpedo bombers when Bismarck is shadowed during daylight.

At startup you also choose how many seconds to wait for a heading input each turn. If no input arrives within that window, Bismarck holds her current course.

Each turn you set a compass heading (0 = N, 90 = E, 180 = S, 270 = W). Time advances 30–60 minutes per turn (5 minutes during combat). Weather, visibility, convoy positions, and the British pursuit all evolve dynamically.

Spy networks occasionally report convoy locations; the last-known position is marked `c` on the map.

### Win / loss conditions

| Outcome | Result |
|---|---|
| All British ships sunk | German victory |
| Bismarck reaches a right-edge port row | Escape to port (scored) |
| Bismarck's damage ≥ hull | Sunk — British victory |
| Bismarck runs out of fuel | British victory |

Scoring is `V1` (German) vs `V2` (British); the ratio determines major / minor / marginal victory.

---

## Porting notes

### BASIC → Python translation

| Atari BASIC | Python equivalent | Notes |
|---|---|---|
| `RND(0)` | `random.random()` | Argument is always a dummy |
| `INT(x)` | `math.floor(x)` | BASIC floors negatives: `INT(-1.5)` = −2, not −1 |
| `ATN(x)` | `math.atan(x)` | Radians, identical |
| `SGN(x)` | `1 if x>0 else (-1 if x<0 else 0)` | Returns −1, 0, or +1 |
| `(x > y)` used as integer | `int(x > y)` | Atari booleans are **0 or +1** (not −1) |
| `A$(1,1)=" "` | string slice replacement | Atari strings are **1-indexed**; slicing is inclusive |
| `RESTORE 200+I*10 : READ N$` | `SHIP_SPECS[i][0]` | Replaced with list lookup |
| `PEEK(764)=255` | always prompt the player | Non-blocking key check; not needed in a turn-based CLI |
| `POKE 82/83/752`, `GRAPHICS 0` | no-op | Screen margins, cursor blanking, text mode — irrelevant on a modern terminal |
| `POSITION col, row` | string building in `display.render()` | Replaced by grid array printed each turn |
| `GOSUB 5000` (delay loop) | `input("[press Enter]")` | Pause for player to read a message |

### Original BASIC structure

| Lines | Purpose |
|---|---|
| 1–90 | Initialization, title screen, fleet selection |
| 100–170 | Ship data loading and starting position setup |
| 200–290 | `DATA` statements: ship names and stats |
| 300 | Subroutine: restore and read ship name into `N$` |
| 400–499 | HUD display: date/time, fuel, speed, heading, damage, weather |
| 500–599 | Screen rendering: plot ships and convoy positions |
| 600–999 | Main game loop: heading input, movement, detection, torpedo bombers |
| 1050–1060 | Speed calculation subroutine |
| 2000 | Driven-back-to-port ending |
| 3000–3590 | Combat resolution: targeting and hit/damage logic |
| 5000 | Delay loop subroutine |
| 7500–8090 | Game-over scenarios and scoring |

---

## Technical reference

### Coordinate system

The grid is 12×12. X is the column (1–12, left→right), Y is the row (1–12, top→bottom). Bismarck starts at X=12, Y=1 (top-right). Ports are at X≥12.5, Y ∈ {1, 7, 9, 12}.

Heading is stored as a math angle in radians:

```python
# compass bearing → internal angle
A = (360 - bearing) * math.pi / 180

# internal angle → compass bearing for display
bearing = int(360.5 - A * 180 / math.pi)
```

Movement per tick:

```python
dx = speed * math.sin(A) * dt * 1.8e-4
dy = speed * math.cos(A) * dt * 1.8e-4
x -= dx
y -= dy
```

Ships bounce off all four walls. Only Bismarck can exit through the right wall — escaping to port requires her Y to match a port row.

### Visibility / detection range

```python
night = T1 > 20 or T1 < 4
s1 = sgn(WW) - int(night)   # WW: -1=foggy, 0=hazy, 1+=clear
SW = {-2: 1, -1: 100, 0: 2500, 1: 10000}[s1]
```

Distance is `D = 10000 * (dx² + dy²)`. A ship is visible when `D ≤ SW`. Carrier aircraft divide D by 9 for detection purposes when it is daytime and not foggy.

### Effective speed after damage

```python
speed_eff = S[k] * (1 - (D[k] / P[k]) ** 2)
```

---

## Future dependency candidates

- `colorama` — cross-platform ANSI color (highlight ship types, damage state)
- `blessed` or `rich` — richer terminal rendering
