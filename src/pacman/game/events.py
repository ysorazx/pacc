"""Things that happen during a level, reported to the session.

The level handles the physics (movement, collisions, eating) and only
*reports* what happened. The session decides what each event is worth
(score, lives, next level). This keeps scoring out of the movement code.
"""

from dataclasses import dataclass

from src.pacman.maze.types import Cell


@dataclass(frozen=True)
class PacgumEaten:
    """The player ate a small pacgum."""

    cell: Cell


@dataclass(frozen=True)
class SuperPacgumEaten:
    """The player ate a super-pacgum (ghosts become edible)."""

    cell: Cell


@dataclass(frozen=True)
class GhostEaten:
    """The player ate an edible ghost."""

    name: str


@dataclass(frozen=True)
class PlayerHit:
    """A normal ghost touched the player."""

    name: str


@dataclass(frozen=True)
class LevelCleared:
    """Every pacgum and super-pacgum has been eaten."""


@dataclass(frozen=True)
class TimeUp:
    """The level timer reached zero."""


GameEvent = (
    PacgumEaten | SuperPacgumEaten | GhostEaten | PlayerHit | LevelCleared | TimeUp
)
