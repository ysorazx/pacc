"""The player: an entity steered by buffered key presses (pure Python)."""

from src.pacman.constants import PLAYER_SPEED
from src.pacman.entities.entity import Entity
from src.pacman.maze.model import MazeModel
from src.pacman.maze.types import Cell, Direction


class Player(Entity):
    """Pac-Man.

    Attributes:
        direction: The direction it is moving, or None if standing.
        wanted: The direction the player asked for, kept until it can
            be taken (a buffered turn).
    """

    def __init__(self, cell: Cell, speed: float = PLAYER_SPEED) -> None:
        """Create the player standing on ``cell``."""
        super().__init__(cell, speed)
        self.direction: Direction | None = None
        self.wanted: Direction | None = None

    def set_wanted(self, direction: Direction) -> None:
        """Remember the direction the player asked for."""
        self.wanted = direction

    def decide(self, maze: MazeModel) -> None:
        """Choose ``next_cell``; called when standing or on arrival."""
        if self.wanted is not None and maze.is_open(self.cell, self.wanted):
            self.direction = self.wanted
        elif self.direction is None or not maze.is_open(self.cell, self.direction):
            self.direction = None
            self.next_cell = self.cell
            return
        self.next_cell = self.direction.step(self.cell)

    def update(self, dt: float, maze: MazeModel) -> None:
        """Advance the player by ``dt`` seconds, turning when possible."""
        if self.next_cell == self.cell:
            self.decide(maze)
        elif self.wanted is not None and self._opposes(self.wanted):
            self.cell, self.next_cell = self.next_cell, self.cell
            self.progress = 1.0 - self.progress
            self.direction = self.wanted
        if self.advance(dt):
            self.decide(maze)

    def _opposes(self, direction: Direction) -> bool:
        """Return True if ``direction`` is the reverse of the current one."""
        current = self.direction
        if current is None:
            return False
        return (direction.dx, direction.dy) == (-current.dx, -current.dy)

    def reset(self, cell: Cell) -> None:
        """Respawn on ``cell`` with no direction and no buffered turn."""
        super().reset(cell)
        self.direction = None
        self.wanted = None
