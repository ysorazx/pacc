# Pac-Man (42 / 1337) — Subject Explained and Architecture Plan

*Subject v1.5 "Ghosts! More ghosts!" · Python ≥ 3.10 · pygame-ce · assigned `mazegenerator` package*

How to read this document:

- **Must** = the subject says it explicitly.
- **Decision** = the subject leaves it open, so the team has to choose and document it.
- **Recommendation** = my opinion on how to do it well.

Part 1 explains the subject. Part 2 proposes the structure (files, classes, interactions), says what to keep or throw away from the existing code, and covers the ghosts.

## Table of contents

1. [Part 1 — The subject explained](#part-1--the-subject-explained)
   - [1.1 What this project really is](#11-what-this-project-really-is)
   - [1.2 Deliverables at a glance](#12-deliverables-at-a-glance)
   - [1.3 Chapter by chapter](#13-chapter-by-chapter)
   - [1.4 Things the subject leaves open](#14-things-the-subject-leaves-open)
2. [Part 2 — Architecture and plan](#part-2--architecture-and-plan)

---

# Part 1 — The subject explained

## 1.1 What this project really is

On the surface: "recreate Pac-Man". In practice: **build a small, well-engineered, shippable software product, with a game as the vehicle.** The game logic is the easy part. The graders mostly check whether:

| Pillar | What they will look at |
|---|---|
| Robustness | Bad config, missing files, a failing maze generator, a corrupted highscore file: **never a traceback**. |
| Integration | You use another group's `mazegenerator` package as-is and adapt to it, not the reverse. |
| Code quality | Type hints, mypy, flake8, docstrings, context managers, OOP, modular design. |
| Product | A working game with menu, HUD, pause, game over, victory, highscores, cheat mode. |
| Delivery | A packaged build on itch.io/Steam (unlisted), a Makefile, a README, project-management documents. |
| Understanding | The review can ask you to change code live. Every line you submit must be explainable. |

What you are meant to learn:

- the game loop (events → update → draw)
- grid-based movement and collisions
- state machines (screens, ghost modes)
- graph search (ghost AI)
- defensive programming and config handling
- software architecture, packaging and project management
- working with a teammate's code and a third-party package

## 1.2 Deliverables at a glance

| # | Deliverable | Subject chapter |
|---|---|---|
| 1 | Playable game launched with `python3 pac-man.py config.json` | IV, V.1 |
| 2 | JSON config with `#` comments, robust to bad values | V.2, V.3 |
| 3 | Mazes from the assigned A-Maze-ing package (`PERFECT=False`) | V.4, VI.1 |
| 4 | Persistent top-10 highscore system | V.5 |
| 5 | UI: main menu, HUD, pause, game over, victory | VI.8 |
| 6 | Cheat mode for the reviewers | VI.5 |
| 7 | Packaged build on a public platform (unlisted/private) + packaging script in the repo | VII |
| 8 | Project-management folder, `README.md`, Makefile, `.gitignore` | VIII, IX, III |

## 1.3 Chapter by chapter

### Chapter II — AI instructions

AI is allowed, but you are judged on **understanding**:

- Use AI for tedious work. Verify and test everything it gives you.
- Walk through the logic with a peer. Peer review is part of the process.
- If you cannot explain a piece of code during the review, you fail the project.
- The README's **Resources** section must say how AI was used: which tasks, which parts.

### Chapter III — Common rules

**Must:**

- Python 3.10 or later.
- Code follows **flake8** (default 79-column limit).
- Handle exceptions gracefully (`try/except`). A crash during the review means the project is non-functional.
- Manage resources with **context managers** (`with open(...)`).
- **Type hints** everywhere, checked by **mypy**. The lint flags include `--disallow-untyped-defs`, so every function needs annotations, including `__init__(...) -> None`.
- **Docstrings** on every function and class (PEP 257, Google or NumPy style).
- A `.gitignore` for Python artifacts. Tests are recommended (pytest) but not graded.

**Makefile — mandatory rules:**

| Rule | What it does |
|---|---|
| `install` | Install dependencies (pip, uv, pipx…). |
| `run` | Run the main script. |
| `debug` | Run it under `pdb`. |
| `clean` | Remove `__pycache__`, `.mypy_cache`, etc. |
| `lint` | `flake8 .` and `mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs` |
| `lint-strict` (optional) | `flake8 .` and `mypy . --strict` |

### Chapter IV — Mandatory part

The game must support: a JSON config with comments, error handling with no crash, levels from the external maze package, a persistent highscore, a polished UI (main menu, game view, game-over), a cheat mode, and deployment to a public platform. The library must be "MLX or similar": every graphical function you use must have an MLX equivalent.

The required game loop:

```mermaid
flowchart LR
    MM["Main Menu"] -->|Start Game| G["Playing (levels 1..N)"]
    G -->|all lives lost| L["Game Over"]
    G -->|last level cleared| W["Victory"]
    L --> N["Enter name"]
    W --> N
    N -->|save highscore| MM
```

### Chapter V — Detailed specifications

**V.1 Usage.**

- `python3 pac-man.py config.json`
- Exactly **one** argument. Every error is handled with a clear message, never a traceback.
- The launcher is `pac-man.py` **with a hyphen**. The existing code calls it `pacman.py`. A hyphenated file cannot be imported as a module, so make it a tiny launcher that imports the real app from a package.
- Because the program takes exactly one argument, there is **no `--cheat` flag**. Cheat mode has to be switched on from inside the game or via the config.

**V.2 Configuration file.**

- Standard JSON plus comments. Lines starting with `#` are ignored. C and C++ styles are optional extras.
- You choose the structure, but you must document the keys in the README and provide robust defaults.
- Suggested keys (names are indicative):

| Key | Suggested value |
|---|---|
| `highscore_filename` | a file name |
| `level` | array of levels, each with `width` and `height` |
| `lives` | 3 |
| `pacgum` | 42 (the subject never says what it means, see 1.4) |
| `points_per_pacgum` | 10 |
| `points_per_super_pacgum` | 50 |
| `points_per_ghost` | 200 |
| `seed` | 42 |
| `level_max_time` | 90 (seconds) |

**V.3 Faulty config.** On a missing or invalid value: **clamp to a safe default, log a clear message, continue.** Unknown keys are ignored. **The config will be changed during the defense**, so nothing may be hard-coded: every number comes from the config with a default.

**V.4 Maze generator.**

- You must **not** write your own generator.
- You get another group's package. Use it **unmodified**. It will be **re-installed** during the review.
- Your loader adapts to its interface.
- `PERFECT` is set to `False`. A perfect maze has exactly one path between any two cells and many dead ends. With `False` the generator removes dead ends and creates loops, which is what Pac-Man needs.
- If the generator fails, handle it cleanly.

**V.5 Highscores.**

- Stored however you like (JSON file, etc.) and documented in the README.
- Robust to file errors (missing, invalid format).
- Names: at most 10 characters, alphanumeric and spaces only. Scores: non-negative integers.
- Keep the **top 10**. Load at start, save at the end of a game, and let the player enter a name after a win **or** a loss. Display them in the main menu.

### Chapter VI — Game specifications

**VI.1 Level structure.**

- Walls and corridors come from the package.
- **Level 1: fixed seed (e.g. 42). Later levels: random mazes.**
- Pacgums (small dots) in most corridors.
- Super-pacgums (power pellets) in the **4 corners**.
- **4 ghosts, one in each corner.**
- The player starts in the **middle** of the maze.

**VI.2 Player.**

- Moves through corridors only, in 4 directions (arrows or WASD).
- 3 lives. Loses one when touched by a ghost, then respawns in the middle.
- Game over at 0 lives. Wins a level when all pacgums are eaten. Wins the game when all levels are done.
- Scoring: pacgum = X, super-pacgum = Y (and ghosts become edible for a short time), edible ghost = Z.

**VI.3 Ghosts.**

- Move autonomously through corridors.
- **Chase** the player when not edible. The behavior is up to you ("distance-based, random, etc.").
- **Run away** when edible.
- Respawn at their corner some seconds after being eaten.

**VI.5 Cheat mode.** For reviewers, so it must really help them test every feature. The subject suggests: invincibility, level skip, ghost freeze, extra lives, faster player, "anything useful".

**VI.6 Scoring.** The score only goes up.

**VI.7 Progression.**

- **At least 10 levels**, each with a time limit (e.g. 90 s). What happens at timeout is your choice.
- The player keeps score and lives between levels.
- Pause and resume must work.
- When the game ends, show the final score, let the player enter a name, then go back to the main menu.

**VI.8 User interface.**

| Screen | Must contain |
|---|---|
| Main menu | Start Game, View Highscores (top 10), Instructions (controls and rules), Exit |
| HUD (always visible) | Score, lives, current level, remaining time |
| Pause menu | Resume, Return to main menu |
| Game over | Final score + name prompt |
| Victory | Final score + congratulation + name prompt |

### Chapters VII–X — Packaging, management, README, submission

- **Packaging (VII):** a complete game installable and launchable from itch.io or Steam as a free **unlisted/private** build. It must be fully functional, include minimal instructions (controls, options, config), and the repo root must contain the packaging script or spec. You may be asked to **regenerate the package during the review**, so it has to be reproducible with one command.
- **Project management (VIII):** a dedicated subdirectory with evidence of a structured approach. Examples from the subject: timeline/Gantt/Kanban, progress versus plan, analysis and choices, risk analysis, team organization, acceptance test plan, blocking points.
- **README (IX), in English:**
  - First line, in italics: `*This project has been created as part of the 42 curriculum by <login1>[, <login2>...].*`
  - Sections: Description, Instructions, Resources (including how AI was used), Configuration, Highscore, Maze Generation, Implementation, General Software Architecture, Project Management (with a link to the management folder).
- **Submission (X):** only what is in the Git repository is reviewed. The review may include a **recode step** (a small live modification), so be able to change any part of your code in a few minutes.

## 1.4 Things the subject leaves open

These are the decisions to settle together (and, if unsure, check with an evaluator).

| # | Question | Recommendation |
|---|---|---|
| 1 | What does `pacgum: 42` in the config mean? | Not used anywhere in the subject. Accept and validate the key, document it as an optional cap on pacgums per level (absent means every eligible corridor cell gets one), and ask staff. |
| 2 | Config defines fewer than 10 levels | The game must have at least 10, so pad up to 10 (repeat or grow the last size) and log it. |
| 3 | What happens at timeout? | Lose a life, reset the timer, keep the board as it is (no pellet farming), game over if no lives remain. |
| 4 | Missing or unreadable config file | Clean message and exit code 1 (there is nothing to clamp). Valid file with bad values: clamp and continue. Invalid JSON: warn and use all defaults. |
| 5 | How is cheat mode activated? | An in-game key (e.g. F1), plus an optional `cheat_mode` config key. A CLI flag is impossible: exactly one argument is allowed. |
| 6 | Does a level end when all pacgums are eaten, or also the super-pacgums? | Require both (stricter and closer to the original). Document it. |
| 7 | pygame versus "MLX equivalent" | pygame's font rendering and `blit` may not have exact MLX equivalents. Ask staff early, and confine pygame to one thin `Gfx` layer (see Part 2). |
| 8 | Prompt for a name if the score is not in the top 10? | Always prompt (the subject says so), store only if it qualifies, and tell the player if it did not. |
| 9 | Number of ghosts configurable? | **No. Exactly 4**, one per corner (VI.1). Keep it a constant. |
| 10 | Key `level` or `levels`? | The subject says names are indicative. Accept both. |

---

# Part 2 — Architecture and plan

## 2.1 Design principles

1. **Logic never imports pygame.** `config/`, `maze/`, `entities/`, `game/`, `ai/` and `highscores/` are pure Python. Only `ui/` and the launcher touch pygame. This gives you three things: logic you can unit-test without a window, clean mypy, and one thin place to adapt if the library has to change (the "MLX equivalent" rule).
2. **One adapter for the foreign package.** Only `maze/adapter.py` imports `mazegenerator`. If the package is re-installed or swapped at review, only that file may need a change.
3. **Config drives everything.** No magic numbers in the game code. Every tunable has a default and a clamp.
4. **Screens are a state machine**, not an `if current_tab == 3` chain.
5. **Fail soft.** Every I/O boundary (config, highscores, generator, fonts) catches its errors, logs a clear message and recovers or exits cleanly.
6. **Few classes, each with one job.** Pellets are plain `set[Cell]`s, not one object per dot.

## 2.2 Layers

```mermaid
flowchart TB
    MAIN["pac-man.py (launcher)"]

    subgraph UI["ui/ : the ONLY code that imports pygame"]
        APP["App + ScreenManager"]
        SCREENS["Screens: menu, play, pause, end, ..."]
        GFX["Gfx facade: fill, blit, text, events"]
    end

    subgraph LOGIC["game/, entities/, ai/ : pure Python"]
        SESSION["GameSession"]
        LEVEL["Level"]
        ENT["Player + 4 Ghosts"]
        AI["Pathfinder + Personalities"]
    end

    subgraph DATA["data and integration"]
        CFG["config/"]
        MAZE["maze/ : adapter + MazeModel"]
        HS["highscores/"]
    end

    EXT[("mazegenerator wheel: not ours, untouched")]

    MAIN --> CFG
    MAIN --> APP
    APP --> SCREENS
    SCREENS --> GFX
    SCREENS --> SESSION
    SESSION --> LEVEL
    LEVEL --> ENT
    ENT --> AI
    LEVEL --> MAZE
    SESSION --> CFG
    MAZE --> EXT
    SCREENS --> HS
```

## 2.3 Startup flow

```mermaid
flowchart TD
    A["python3 pac-man.py config.json"] --> B{"exactly 1 argument?"}
    B -->|no| E1["print usage, exit 1"]
    B -->|yes| C["read file, drop comment lines"]
    C --> D{"readable?"}
    D -->|no| E2["clear message, exit 1"]
    D -->|yes| P{"valid JSON?"}
    P -->|no| F["warn, use all defaults"]
    P -->|yes| G["sanitize every key: clamp + log"]
    F --> H
    G --> H["load highscores (tolerant)"]
    H --> I["init window"]
    I --> J["main menu loop"]
```

## 2.4 Proposed repository layout

```text
repo-root/
├── pac-man.py                  # exact name from the subject; 5-line launcher
├── config.json                 # example config WITH # comments
├── Makefile                    # install run debug clean lint lint-strict (+ test, package)
├── pyproject.toml              # deps (uv); path to the mazegenerator wheel
├── README.md                   # first line in italics + all required sections
├── .gitignore                  # pycache, .venv, .mypy_cache, build/, dist/ ... (NOT the .spec file)
├── libs/
│   └── mazegenerator-*.whl     # the assigned package, untouched
├── assets/
│   ├── fonts/
│   └── images/                 # optional sprites
├── packaging/
│   ├── pacman.spec             # PyInstaller spec (must stay tracked in Git)
│   ├── build.sh                # one command to regenerate the package
│   └── PLAYER_README.txt       # in-package controls / options / config help
├── project_management/         # timeline, risks, test plan, team organisation, blockers
├── tests/                      # pytest (not graded, but you will be glad you wrote them)
└── src/pacman/
    ├── __init__.py
    ├── app.py                  # main(): wire everything and start the App
    ├── constants.py            # default speeds, durations, min/max sizes
    ├── paths.py                # resource_path() for assets, user_data_path() for scores
    │
    ├── config/
    │   ├── loader.py           # read file, strip comments, json.loads, never raises
    │   ├── models.py           # GameConfig, LevelConfig (dataclasses)
    │   └── sanitize.py         # clamp / default / log each key
    │
    ├── maze/
    │   ├── adapter.py          # ONLY file that imports mazegenerator; raises MazeGenerationError
    │   ├── model.py            # MazeModel: walls, open_neighbors, corners, start cell
    │   └── types.py            # Cell = tuple[int, int], Direction enum (dx, dy, wall bit)
    │
    ├── ai/
    │   ├── pathfinder.py       # BFS distance map, next-step helpers
    │   └── personalities.py    # 4 target strategies (see 2.8)
    │
    ├── entities/
    │   ├── entity.py           # base: cell, next cell, progress, speed
    │   ├── player.py
    │   └── ghost.py            # Ghost + GhostMode
    │
    ├── game/
    │   ├── level.py            # one maze: entities, pellets, timer, update() -> events
    │   ├── session.py          # score, lives, level index, moving between levels
    │   ├── events.py           # PacgumEaten, GhostEaten, PlayerHit, LevelCleared, TimeUp
    │   └── cheats.py           # CheatState: invincible, freeze, speed, skip ...
    │
    ├── highscores/
    │   └── store.py            # HighscoreStore, ScoreEntry, name validation, atomic save
    │
    └── ui/
        ├── gfx.py              # the only pygame wrapper: window, fill, blit, text, key events
        ├── screen.py           # Screen base class + ScreenManager
        ├── widgets.py          # Button, Label, TextInput
        ├── maze_renderer.py    # pre-renders walls once, draws dots/entities per frame
        ├── hud.py
        └── screens/
            ├── main_menu.py
            ├── highscores.py
            ├── instructions.py
            ├── play.py
            ├── pause.py
            └── end.py          # GameOver and Victory (same layout, name entry)
```

## 2.5 Domain classes and how they interact

```mermaid
classDiagram
    direction LR

    class GameConfig {
        +int lives
        +int points_per_pacgum
        +int points_per_super_pacgum
        +int points_per_ghost
        +int seed
        +int level_max_time
        +str highscore_filename
        +list~LevelConfig~ levels
    }
    class LevelConfig {
        +int width
        +int height
    }
    class MazeAdapter {
        +generate(width, height, seed) MazeModel
    }
    class MazeModel {
        +int width
        +int height
        +is_open(cell, direction) bool
        +open_neighbors(cell) list~Cell~
        +is_sealed(cell) bool
        +corners() list~Cell~
        +start_cell() Cell
        +corridor_cells() list~Cell~
    }
    class Pathfinder {
        +distance_map(maze, target) list
        +best_neighbor(maze, dmap, cell, flee) Cell
    }
    class Entity {
        <<abstract>>
        +Cell cell
        +Cell next_cell
        +float progress
        +float speed
        +update(dt, maze)
    }
    class Player {
        +Direction wanted
        +set_wanted(direction)
    }
    class Ghost {
        +str name
        +Cell home
        +GhostMode mode
        +float respawn_timer
        +make_edible(seconds)
        +on_eaten()
    }
    class GhostPersonality {
        <<abstract>>
        +pick_target(ghost, player, maze) Cell
    }
    class Level {
        +MazeModel maze
        +Player player
        +list~Ghost~ ghosts
        +set~Cell~ pacgums
        +set~Cell~ super_pacgums
        +float time_left
        +update(dt) list~GameEvent~
    }
    class GameSession {
        +int score
        +int lives
        +int level_index
        +start_level()
        +update(dt)
        +apply(events)
        +is_game_over() bool
        +is_victory() bool
    }
    class CheatState {
        +bool invincible
        +bool freeze_ghosts
        +float speed_boost
    }
    class HighscoreStore {
        +load() list~ScoreEntry~
        +qualifies(score) bool
        +add(name, score) bool
        +save()
    }
    class ScoreEntry {
        +str name
        +int score
    }

    GameConfig "1" *-- "1..*" LevelConfig
    GameSession --> GameConfig : reads
    GameSession --> MazeAdapter : one maze per level
    MazeAdapter ..> MazeModel : creates
    GameSession "1" *-- "1" Level : current
    GameSession o-- CheatState
    Level *-- MazeModel
    Level *-- Player
    Level "1" *-- "4" Ghost
    Entity <|-- Player
    Entity <|-- Ghost
    Ghost --> GhostPersonality : decides target
    Ghost ..> Pathfinder : steps with
    GhostPersonality <|-- ChasePersonality
    GhostPersonality <|-- AmbushPersonality
    GhostPersonality <|-- ErraticPersonality
    GhostPersonality <|-- ShyPersonality
    HighscoreStore "1" *-- "0..10" ScoreEntry
```

**Who is responsible for what:**

| Class | Responsibility | Knows about | Must NOT know about |
|---|---|---|---|
| `MazeAdapter` | Call the foreign package, validate its output, convert to `MazeModel`, raise `MazeGenerationError` | `mazegenerator` | pygame, game rules |
| `MazeModel` | Answer "which neighbors are open?", "where are the corners / the middle?". Stores only the 4 wall bits per cell (bit 1 = top, 2 = right, 4 = bottom, 8 = left; a set bit is a wall) | walls | rendering |
| `Entity` | Move from cell to next cell with `progress` going 0 → 1, then ask what comes next | `MazeModel` | UI |
| `Player` | Remember the wanted direction and turn when possible | `MazeModel` | ghosts |
| `Ghost` | Own mode (`NORMAL`, `EDIBLE`, `EATEN`), home corner, respawn timer. Ask its personality for a target, then step via `Pathfinder` | `Pathfinder`, personality | scoring |
| `Level` | One maze: eat pellets, resolve collisions, run the timer. `update(dt)` returns **events** | all entities | score, lives, UI |
| `GameSession` | Score, lives, level progression, applying events, win/lose detection | `Level`, `GameConfig`, `CheatState` | pygame |
| `HighscoreStore` | Load (tolerant), validate, insert, trim to 10, atomic save | files | game state |

Why return events from `Level`? It keeps scoring out of the physics code. When the reviewer says "change the points for a ghost", the change is in one place (`GameSession.apply`).

### Movement model (easy to explain)

- Positions are **integer cells**. An entity is either standing on a cell or moving from `cell` to `next_cell` with `progress` between 0 and 1.
- Drawing position = `cell + (next_cell - cell) * progress`.
- When `progress` reaches 1, the entity arrives and decides the next step: the player from `wanted` (a buffered key press), a ghost from its AI.
- A player may reverse at any moment. Ghosts decide only on arrival, and do not U-turn unless they are in a dead end.
- Collision: same cell, or distance below about 0.6 cell, or the two entities swapped cells in one step.
- Time comes from `dt` (clamped, e.g. at most 50 ms) so a slow frame cannot teleport anyone through a wall.

## 2.6 UI classes

```mermaid
classDiagram
    direction TB

    class App {
        +run()
    }
    class Gfx {
        <<facade>>
        +fill_rect(rect, color)
        +draw_image(image, x, y)
        +draw_text(text, x, y, size, color)
        +poll_events() list
        +flip()
    }
    class ScreenManager {
        +switch_to(name)
        +push(screen)
        +pop()
    }
    class Screen {
        <<abstract>>
        +handle_event(event)
        +update(dt)
        +draw(gfx)
    }
    class MainMenuScreen
    class HighscoresScreen
    class InstructionsScreen
    class PlayScreen
    class PauseScreen
    class EndScreen {
        +bool victory
    }
    class Button {
        +str label
        +on_click
        +hit(x, y) bool
    }
    class TextInput {
        +str value
        +handle_key(key)
    }
    class MazeRenderer {
        +prepare(maze)
        +draw(gfx, level)
    }
    class Hud {
        +draw(gfx, session)
    }

    App --> ScreenManager
    App --> Gfx
    ScreenManager o-- Screen
    Screen <|-- MainMenuScreen
    Screen <|-- HighscoresScreen
    Screen <|-- InstructionsScreen
    Screen <|-- PlayScreen
    Screen <|-- PauseScreen
    Screen <|-- EndScreen
    MainMenuScreen *-- Button
    EndScreen *-- TextInput
    PlayScreen *-- MazeRenderer
    PlayScreen *-- Hud
```

### Screen flow

```mermaid
stateDiagram-v2
    [*] --> MainMenu
    MainMenu --> Playing : Start Game
    MainMenu --> Highscores : View Highscores
    MainMenu --> Instructions : Instructions
    MainMenu --> [*] : Exit
    Highscores --> MainMenu : back
    Instructions --> MainMenu : back
    Playing --> Paused : ESC
    Paused --> Playing : Resume
    Paused --> MainMenu : Return to main menu
    Playing --> GameOver : no lives left
    Playing --> Victory : last level cleared
    GameOver --> MainMenu : name entered, score saved
    Victory --> MainMenu : name entered, score saved
```

## 2.7 What happens in one frame

```mermaid
sequenceDiagram
    participant App
    participant Play as PlayScreen
    participant Session as GameSession
    participant Level
    participant Ghost
    participant Path as Pathfinder

    App->>Play: handle_event(key press)
    Play->>Session: set wanted direction
    App->>Play: update(dt)
    Play->>Session: update(dt)
    Session->>Level: update(dt)
    Level->>Level: move player, turn at cell centers
    Level->>Ghost: update(dt, player)
    Ghost->>Path: next step toward target
    Path-->>Ghost: neighbor cell
    Level->>Level: eat pellets, collisions, timer
    Level-->>Session: list of events
    Session->>Session: score, lives, next level?
    App->>Play: draw(gfx)
```

## 2.8 The ghosts

**Exactly 4 ghosts**, one per corner, fixed by the subject (VI.1). The foreword even gives each a personality: *Blinky chases, Pinky ambushes, Inky is unpredictable, Clyde is weird.* Use that: four different behaviors on one shared movement engine.

| Ghost | Home corner | Target cell it heads for | Feel |
|---|---|---|---|
| Blinky (red) | bottom-right | the player's cell | relentless |
| Pinky (pink) | bottom-left | about 4 cells ahead of the player in his direction (snap to the nearest open cell) | ambusher |
| Inky (cyan) | top-left | with probability p: the player's cell, otherwise a random open neighbor | unpredictable |
| Clyde (orange) | top-right | the player if farther than about 8 steps, otherwise his own corner | shy / weird |

**Shared movement rule** (when a ghost arrives on a cell):

1. Candidates are `maze.open_neighbors(cell)`, excluding the cell it came from unless that is the only option.
2. **NORMAL:** pick the candidate with the smallest BFS distance to the personality's target.
3. **EDIBLE:** pick the candidate with the **largest** BFS distance from the player. Slower, about 60 % speed.
4. **EATEN:** the ghost is hidden. After `ghost_respawn_s` (5 s) it reappears on its home corner as NORMAL.

**Pathfinder:** one BFS from the target gives a distance for every cell. For about 900 cells that costs well under a millisecond, so recompute it whenever the target cell changes. That is at most 4 BFS runs per update.

**Mode changes:**

```mermaid
stateDiagram-v2
    [*] --> Normal : level start
    Normal --> Edible : player eats a super-pacgum
    Edible --> Edible : another super-pacgum resets the timer
    Edible --> Normal : timer expires
    Edible --> Eaten : touched by player, +Z points
    Eaten --> Normal : respawn delay over, back at home corner
```

A touch while NORMAL costs the player a life (unless invincible by cheat). Then the player goes back to the middle, ghosts go back to their corners, and a short "READY" pause (about 1.5 s) gives a fair restart.

Optional polish for difficulty: ghost speed grows slightly each level, and Inky's chase probability p rises.

## 2.9 Config example and clamping

```text
# Pac-Man configuration. Lines starting with # are comments.
{
  "highscore_filename": "highscores.json",
  "lives": 3,
  "points_per_pacgum": 10,
  "points_per_super_pacgum": 50,
  "points_per_ghost": 200,
  "seed": 42,
  "level_max_time": 90,
  "levels": [
    {"width": 20, "height": 15},
    {"width": 22, "height": 17},
    {"width": 24, "height": 19},
    {"width": 26, "height": 21},
    {"width": 28, "height": 23},
    {"width": 28, "height": 25},
    {"width": 30, "height": 27},
    {"width": 30, "height": 29},
    {"width": 32, "height": 31},
    {"width": 32, "height": 33}
  ]
}
```

| Key | Valid | Default | If invalid |
|---|---|---|---|
| `highscore_filename` | non-empty string | `highscores.json` | default + log |
| `lives` | int 1 to 99 | 3 | clamp / default + log |
| `points_per_pacgum` | int ≥ 0 | 10 | default + log |
| `points_per_super_pacgum` | int ≥ 0 | 50 | default + log |
| `points_per_ghost` | int ≥ 0 | 200 | default + log |
| `seed` | int ≥ 1 | 42 | default + log |
| `level_max_time` | int 10 to 3600 | 90 | clamp + log |
| `levels` | list of `{width, height}`, each 8 to 60 | 10 growing sizes | bad entries replaced, list padded to 10 |
| unknown keys | n/a | n/a | ignored |

Level 1 uses `seed`. Later levels pass seed 0 to the generator, which means "random".

**Generator call (the one the existing code gets wrong):**

```python
gen = MazeGenerator(size=(width, height), perfect=False, seed=seed)
gen.generate(seed)
```

## 2.10 Highscores

- File: a JSON **list** of `{"name": str, "score": int}`, sorted by score descending, at most 10 entries. A list, not a name-to-score dict, so two players with the same name do not overwrite each other.
- Load: a missing file means an empty list. A broken file means log it and start empty. Invalid entries are skipped one by one, never the whole file.
- Name rules: 10 characters maximum, alphanumeric and spaces only, empty becomes `PLAYER`.
- Save: write to a temp file, then `os.replace`, inside `with`. A crash mid-write cannot corrupt the scores.
- Location: dev mode uses the project folder. The packaged build must write to a user-writable folder (`paths.user_data_path()`), because the bundle itself may be read-only.

## 2.11 Cheat mode

Toggle with **F1** (HUD shows a "CHEAT" badge), plus an optional `cheat_mode` config key. Keys are made to let a reviewer test **every** feature quickly:

| Key | Effect | Feature it lets them test |
|---|---|---|
| I | invincible | ghosts everywhere without dying |
| N | next level | level progression, level 10, victory screen |
| F | freeze ghosts | movement and pellets without pressure |
| L | +1 life | game over, lives carry over |
| T | +30 s | timeout without waiting |
| S | speed boost | fast tour of the maze |
| E | leave only one pacgum | level win condition |
| G | make ghosts edible | flee behavior, ghost scoring, respawn |
| K | kill the player | game over screen, highscore entry |

## 2.12 Verdict on the existing code (`younes/pacman`)

| Existing | Verdict | Why |
|---|---|---|
| `pacman.py` | **Rename** to `pac-man.py`, shrink to a launcher, remove the debug `print` | Subject requires that exact name |
| `argument_parcer.py` | **Rewrite** small (typo in name, non-PEP8 class name) | Keep the "exactly one argument" idea |
| `json_filter_validation.py` | **Keep the idea, rewrite** | Comment stripping is right, but a missing file returns `None` and crashes; also join lines with a newline |
| `data_container.py` (pydantic) | **Replace** with dataclasses + `sanitize.py` | Pydantic raises on bad values; the subject wants clamp and continue. Defaults for super-pacgum and ghost points are 0 instead of 50 and 200. Only 3 levels |
| `Game` (`game.py`) | **Split** into `App` + `ScreenManager` | The `if current_tab == n` chain does not scale to pause, win, lose and name entry. Keep the pygame init and 60 FPS loop |
| `tab.py` | **Keep as** `Screen` base class | Right idea; give it `handle_event`, `update`, `draw` |
| `main_menu_tab.py` | **Keep the look**, rewire with button callbacks | Colors, fonts and the title trick work |
| `instructions_tab.py` | **Keep**, move the text to a constant | Fine content |
| `view_highscores_tab.py` | **Split**: loading goes to `HighscoreStore`, drawing stays | It currently calls `exit(1)` on a bad file |
| `button.py`, `text.py` | **Keep**, add an `on_click` callback, cache the font-size search | Reusable widgets |
| `game_tab.py` | **Rewrite** | Fix the generator call, move generation to `MazeAdapter`, move sizing to `MazeRenderer` |
| `maze.py`, `cell.py`, `wall.py` | **Scrap** the object-per-wall rendering | Hundreds of `Surface` objects are redrawn every frame. Pre-render the walls once into one image and blit it. The +16 / +32 flag hack is replaced by explicit sets for pellets and corners |
| `player.py`, `gost.py` (empty) | **Fill**, move to `entities/`, rename to `ghost.py` | Planned but not written |
| `pac_gum.py`, `super_pac_gum.py`, `variable.py` (empty) | **Scrap** | A class per dot is not needed; use `set[Cell]` |
| `lose_tab.py`, `win_tab.py` (empty) | **Merge** into one `EndScreen` | Same layout, only the title differs |
| `pause_tab.py` (empty) | **Fill** | Required by VI.8 |
| `highscores.json` copies (root and `src/cache/`) | **Keep one**, list format | Two copies, one empty (that is invalid JSON); dict format |
| `learn/arcade_l/`, `yassine/`, top-level `pacman/` skeleton, `YASSIN_READ_THIS`, `.pyc` files | **Keep out of the submitted repo** (or move sketches like `pacman.excalidraw` into `project_management/` as evidence) | Only the real project should be reviewed |
| `Makefile` (only `run`) | **Extend** | Needs install, debug, clean, lint (and lint-strict) |

## 2.13 Build order

| Step | Goal | Done when |
|---|---|---|
| 0 | Repo hygiene | `pac-man.py` launches, `.gitignore`, Makefile with all rules, `make lint` runs |
| 1 | Config | Garbage config files never crash and always give a log line plus defaults |
| 2 | Maze | Adapter fixed (`perfect=False`, seed works), `MazeModel`, renderer draws it |
| 3 | Player + pellets | Move with arrows/WASD, eat dots, score appears |
| 4 | Ghosts | 4 ghosts with personalities, edible mode, respawn |
| 5 | Session | Lives, timer, 10 levels, pause, game over, victory |
| 6 | Highscores | Name entry, top 10 saved and shown, corrupted file survives |
| 7 | Cheat mode | Each cheat in 2.11 works |
| 8 | Hardening | mypy and flake8 clean, tests for `MazeModel`, `Pathfinder`, `HighscoreStore`, config |
| 9 | Delivery | `make package`, itch.io unlisted build tested on a clean machine, README, project-management folder |

**Splitting between two people (suggestion):**

- *Person A:* config, highscores, screens and widgets, renderer, packaging.
- *Person B:* `MazeModel`, entities, ghost AI, `Level`, `GameSession`, cheats.

They meet at three agreed interfaces: `MazeModel`, `GameSession.update()`, and `Direction` / `Cell`.

## 2.14 Acceptance checklist (subject → where it lives)

| Requirement | Module | Done |
|---|---|---|
| Exactly one CLI argument, no traceback | `pac-man.py`, `config/loader.py` | ☐ |
| `#` comments in config | `config/loader.py` | ☐ |
| Clamp, log, continue; unknown keys ignored | `config/sanitize.py` | ☐ |
| Package used unmodified, `PERFECT=False`, errors handled | `maze/adapter.py` | ☐ |
| Level 1 fixed seed, later levels random | `game/session.py` | ☐ |
| Pacgums in corridors, super-pacgums in 4 corners | `game/level.py` | ☐ |
| 4 ghosts, one per corner | `game/level.py`, `entities/ghost.py` | ☐ |
| Player starts in the middle and respawns there | `maze/model.py`, `game/level.py` | ☐ |
| Ghosts chase, flee when edible, respawn after eaten | `ai/`, `entities/ghost.py` | ☐ |
| Lives, score only increases, X / Y / Z points from config | `game/session.py` | ☐ |
| At least 10 levels, timer per level, timeout rule | `game/session.py`, config | ☐ |
| Score and lives kept between levels | `game/session.py` | ☐ |
| Pause / resume | `ui/screens/pause.py` | ☐ |
| HUD: score, lives, level, time | `ui/hud.py` | ☐ |
| Main menu: Start, Highscores, Instructions, Exit | `ui/screens/main_menu.py` | ☐ |
| Game over and victory with name entry | `ui/screens/end.py` | ☐ |
| Top 10, names ≤ 10 alphanumeric/space, robust file | `highscores/store.py` | ☐ |
| Cheat mode | `game/cheats.py` | ☐ |
| Type hints, docstrings, flake8, mypy | everywhere | ☐ |
| Makefile rules | `Makefile` | ☐ |
| README sections (English, italic first line) | `README.md` | ☐ |
| Project-management folder | `project_management/` | ☐ |
| Unlisted itch.io/Steam build, reproducible package script | `packaging/` | ☐ |
| Recode step: be able to change any part in minutes | the whole team | ☐ |

## 2.15 Makefile starting point

```make
PY      ?= python3
CONFIG  ?= config.json

install:
	uv sync

run:
	$(PY) pac-man.py $(CONFIG)

debug:
	$(PY) -m pdb pac-man.py $(CONFIG)

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .mypy_cache .pytest_cache build dist

lint:
	flake8 .
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports \
	       --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 .
	mypy . --strict

.PHONY: install run debug clean lint lint-strict
```

(The `.venv` folder should be excluded from flake8 in a `.flake8` file so `flake8 .` only checks your own code.)
