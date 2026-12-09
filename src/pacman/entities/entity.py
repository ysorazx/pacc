"""Base class for anything that moves cell to cell (pure Python)."""

from src.pacman.maze.types import Cell  # Cell = tuple[int, int] (x, y)


class Entity:
    """A thing standing on a cell or moving to a neighbouring cell.

    Attributes:
        cell: The cell it is on (or leaving).
        next_cell: The cell it is heading to; equals ``cell`` if standing.
        progress: How far along the edge it is, from 0 to 1.
        speed: Movement speed in cells per second.
    """

    def __init__(self, cell: Cell, speed: float) -> None:
        """Place the entity, standing still, on ``cell``."""
        self.cell: Cell = cell
        self.next_cell: Cell = cell
        self.progress: float = 0.0  # fraction of the edge, 0 to 1
        self.speed: float = speed

    @property
    def pos(self) -> tuple[float, float]:
        """Return the drawing position in cell units, as (x, y)."""
        x, y = self.cell
        next_x, next_y = self.next_cell
        #position is the current cell plus the progress along the edge to the next cell
        # position with dicimal values, so we can draw the entity in between cells
        # and also to check for collisions with other entities accurately, since they may be in between cells as well
        return (x + (next_x - x) * self.progress, y + (next_y - y) * self.progress)

    def advance(self, dt: float) -> bool:
        """Move along the current edge for ``dt`` seconds.

        Args:
            dt: Time since the last update, in seconds.

        Returns:
            True if the entity arrived on ``next_cell`` during this call.
        """
        if self.next_cell == self.cell:
            return False
        self.progress += self.speed * dt
        if self.progress >= 1.0:
            self.cell = self.next_cell
            self.progress = 0.0
            return True
        return False

    def reset(self, cell: Cell) -> None:
        """Put the entity back, standing still, on ``cell``."""
        self.cell = cell
        self.next_cell = cell
        self.progress = 0.0
