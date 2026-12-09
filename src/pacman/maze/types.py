"""Basic types shared by the maze, the AI and the entities."""
from enum import Enum

Cell = tuple[int, int]  # (x, y), y grows downward

# low 4 bits of a maze int are walls: 1=top 2=right 4=bottom 8=left
WALL_BITS = 15


class Direction(Enum):
    """The four moves. Value = (dx, dy, wall bit that blocks this move)."""

    UP = (0, -1, 1)
    RIGHT = (1, 0, 2)
    DOWN = (0, 1, 4)
    LEFT = (-1, 0, 8)

    @property
    def dx(self) -> int:
        return self.value[0]

    @property
    def dy(self) -> int:
        return self.value[1]

    @property
    def wall(self) -> int:
        return self.value[2]

    def step(self, cell: Cell) -> Cell:
        """Return the cell reached by moving once in this direction."""
        return (cell[0] + self.dx, cell[1] + self.dy)
