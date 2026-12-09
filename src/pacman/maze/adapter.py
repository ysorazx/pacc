"""The only file that talks to the mazegenerator package.

The package takes a size, a seed and perfect=False, and returns a maze
as a grid (list of lists) of ints representing the maze structure, (walls on each side of each cell)
This file wraps that grid in a MazeModel.
"""

from mazegenerator import MazeGenerator

from .model import MazeModel


class MazeGenerationError(Exception):
    """Raised when the generator fails or returns nonsense."""


def generate(width: int, height: int, seed: int) -> MazeModel:
    """Build one non-perfect maze. seed=0 means a random maze.

    Args:
        width: Number of columns (cells).
        height: Number of rows (cells).
        seed: The same seed gives the same maze; 0 gives a random one.

    Returns:
        A MazeModel built from the generated grid.

    Raises:
        MazeGenerationError: If the package fails for any reason.
    """
    try:
        gen = MazeGenerator(size=(width, height), perfect=False, seed=seed)
        # build it if the constructor did not,(just in case)
        if not gen.maze:
            gen.generate(seed)
        # OUT: gen.maze = `height` rows, each a list of `width` ints.
        #      Each int holds one cell's walls (a set bit = a wall):
        #      1 top, 2 right, 4 bottom, 8 left. 15 = sealed ("42").
        return MazeModel(gen.maze)
        # MazeModel wraps the grid (check model.py for info on the methods it provides)
    except Exception as exc:
        # Hide the package's own errors behind one known error type.
        raise MazeGenerationError(f"maze generation failed: {exc}") from exc
