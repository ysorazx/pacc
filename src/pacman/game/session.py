"""A whole game: score, lives and the move from level to level."""

import random
from enum import Enum

from src.pacman.config.models import Data
from src.pacman.constants import MIN_LEVELS
from src.pacman.game.cheats import CheatState
from src.pacman.game.events import (
    GameEvent,
    GhostEaten,
    LevelCleared,
    PacgumEaten,
    PlayerHit,
    SuperPacgumEaten,
    TimeUp,
)
from src.pacman.game.level import Level
from src.pacman.maze.adapter import generate


class SessionState(Enum):
    """Where the game currently stands."""

    PLAYING = "playing"
    GAME_OVER = "game_over"
    VICTORY = "victory"


class GameSession:
    """One run of the game, from level 1 until victory or game over.

    Attributes:
        config: The validated configuration.
        cheats: The cheat switches (all off until enabled).
        score: Current score; it never decreases.
        lives: Lives left.
        level_index: Index of the current level, starting at 0.
        level: The level being played.
        state: PLAYING, GAME_OVER or VICTORY.
        rng: Random generator shared with the level and its ghosts.
    """

    def __init__(self, config: Data) -> None:
        """Start a new game on level 1.

        Raises:
            MazeGenerationError: If the first maze cannot be generated.
        """
        self.config: Data = config
        #check model.py for info on the config values, they are validated there
        self.cheats: CheatState = CheatState()
        self.score: int = 0
        self.lives: int = config.lives
        self.level_index: int = 0
        self.state: SessionState = SessionState.PLAYING
        self.rng: random.Random = random.Random(config.seed)
        self.level: Level = self._build_level()


    #btw @property makes a method behave like a plain attribute: 
    # you call it without parentheses, and Python runs the method each time you read it
    # their value is derived from another var that is why we use property here
    # so we don't have to store them and keep them in sync with the actual values
    @property
    def total_levels(self) -> int:
        """Return how many levels the game has (at least MIN_LEVELS)."""
        # if the config has fewer levels than MIN_LEVELS, the last one repeats.
        return max(MIN_LEVELS, len(self.config.levels))

    @property
    def level_number(self) -> int:
        """Return the current level as shown to the player (from 1)."""
        return self.level_index + 1

    @property
    def is_game_over(self) -> bool:
        """Return True if the player lost all lives."""
        return self.state is SessionState.GAME_OVER

    @property
    def is_victory(self) -> bool:
        """Return True if every level was completed."""
        return self.state is SessionState.VICTORY

    def _build_level(self) -> Level:
        """Generate the maze for ``level_index`` and build its Level."""
        levels = self.config.levels
        # list[Level], level is a pydantic model with width and height attributes
        size = levels[min(self.level_index, len(levels) - 1)]
        # size is  alevel object(widht and height of current level),
        # Fewer configured levels than needed: the last size repeats.
        # picks either current level index or last available one if we are beyond the configured levels
        # Level 1 uses the fixed seed(subject wants that for some reason), later levels are random (seed 0).
        seed = self.config.seed if self.level_index == 0 else 0
        maze = generate(size.width, size.height, seed)
        return Level(maze, self.config.level_max_time, self.rng)
        # YOUNESS THIS IS IMPORTANT 
        # returns a Level object, which is the actual game board with player, ghosts, pacgums, etc.
        # we keep using level.update(dt) to advance the game, and it returns events that we handle in apply()

    def update(self, dt: float) -> None:
        """Advance the game by ``dt`` seconds and apply what happened."""
        if self.state is not SessionState.PLAYING:
            return
        # The level moves things and reports; we decide what it means.
        self.apply(self.level.update(dt, self.cheats))

    def apply(self, events: list[GameEvent]) -> None:
        """Turn level events into score, lives and level changes."""
        for event in events:
            match event:
                case PacgumEaten():
                    self.score += self.config.points_per_pacgum
                case SuperPacgumEaten():
                    self.score += self.config.points_per_super_pacgum
                case GhostEaten():
                    self.score += self.config.points_per_ghost
                case PlayerHit():
                    # The level already put everyone back at the start.
                    self._lose_life()
                case TimeUp():
                    # Cost a life, restart the timer, keep the board.
                    self._lose_life()
                    self.level.time_left = float(self.config.level_max_time)
                case LevelCleared():
                    self._next_level()
            # Game ended (or level replaced): ignore the remaining events.
            if self.state is not SessionState.PLAYING:
                break

    def _lose_life(self) -> None:
        """Remove a life; switch to GAME_OVER when none are left."""
        self.lives -= 1
        if self.lives <= 0:
            self.lives = 0
            self.state = SessionState.GAME_OVER

    def _next_level(self) -> None:
        """Move to the next level, or to VICTORY after the last one."""
        self.level_index += 1
        if self.level_index >= self.total_levels:
            self.state = SessionState.VICTORY
        else:
            # Score and lives live here, so they carry over by themselves.
            self.level = self._build_level()

    # cheats (btw only work while ``cheats.enabled``) 

    def skip_level(self) -> None:
        """Cheat: win the current level immediately."""
        if self.cheats.enabled and self.state is SessionState.PLAYING:
            self._next_level()

    def add_life(self) -> None:
        """Cheat: give the player one more life."""
        if self.cheats.enabled:
            self.lives += 1

    def add_time(self, seconds: float = 30.0) -> None:
        """Cheat: add ``seconds`` to the level timer."""
        if self.cheats.enabled:
            self.level.time_left += seconds

    def kill_player(self) -> None:
        """Cheat: end the game now (to test the game-over screen)."""
        if self.cheats.enabled and self.state is SessionState.PLAYING:
            self.lives = 0
            self.state = SessionState.GAME_OVER
