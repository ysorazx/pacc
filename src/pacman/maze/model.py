"""Pygame-free maze: answers 'which way can I go from this cell?'."""
from .types import WALL_BITS, Cell, Direction


class MazeModel:
    """
    Takes the list of Walls and answers questions about the maze:

        which way can I go from this cell? (open_neighbors)
        which cells are corners? (corners)
        which cells are corridors? (corridor_cells)
        is this cell sealed? (is_sealed)
        is there a wall in this direction? (is_open)
        is this cell inside the maze? (in_bounds)
    """

    def __init__(self, walls: list[list[int]]) -> None:
        self.walls = [[v & WALL_BITS for v in row] for row in walls]
        self.height = len(self.walls)
        self.width = len(self.walls[0])

    def in_bounds(self, cell: Cell) -> bool:
        return 0 <= cell[0] < self.width and 0 <= cell[1] < self.height

    def is_open(self, cell: Cell, direction: Direction) -> bool:
        """True if there is no wall on that side and the target is inside."""
        if self.walls[cell[1]][cell[0]] & direction.wall:
            return False
        return self.in_bounds(direction.step(cell))

    def open_neighbors(self, cell: Cell) -> list[Cell]:
        return [d.step(cell) for d in Direction if self.is_open(cell, d)]

    def is_sealed(self, cell: Cell) -> bool:
        """The '42' block: all four walls closed."""
        return self.walls[cell[1]][cell[0]] == WALL_BITS

    def corners(self) -> list[Cell]:
        w, h = self.width - 1, self.height - 1
        return [(0, 0), (w, 0), (0, h), (w, h)]

    def corridor_cells(self) -> list[Cell]:
        return [(x, y) for y in range(self.height)
                for x in range(self.width) if not self.is_sealed((x, y))]
