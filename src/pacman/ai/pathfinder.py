"""Pathfinding helpers for the ghosts (pure Python, no pygame).

One breadth-first search (BFS) from a target cell fills a distance
table. A ghost on any cell then steps to the neighbour with the best
number, so no path is ever stored.
"""

import random
from collections import deque

from src.pacman.maze.model import MazeModel
from src.pacman.maze.types import Cell

DistMap = list[list[int]]  # dist[y][x] = steps to the target, -1 = unreachable


def distance_map(maze: MazeModel, target: Cell) -> DistMap:
    """Compute the walking distance from every cell to a target cell.

    Runs a BFS from the target through open passages, so the first time
    a cell is reached is its shortest distance. One map can be shared by
    all ghosts that have the same target.

    Args:
        maze: The maze to search.
        target: The cell the distances are measured to, as (x, y).

    Returns:
        A grid indexed ``dist[y][x]``: 0 at the target, the step count
        for reachable cells, and -1 for cells that cannot be reached.
    """

    dist: DistMap = [[-1] * maze.width for _ in range(maze.height)]
    dist[target[1]][target[0]] = 0
    cell_queue = deque([target])
    while cell_queue:
        cell = cell_queue.popleft()
        for neighbor in maze.open_neighbors(cell):
            if dist[neighbor[1]][neighbor[0]] == -1:
                dist[neighbor[1]][neighbor[0]] = dist[cell[1]][cell[0]] + 1
                cell_queue.append(neighbor)

    return dist


def best_neighbor(
    maze: MazeModel,
    dist: DistMap,
    cell: Cell,
    came_from: Cell | None,
    flee: bool,
    rng: random.Random,
) -> Cell:
    """Choose the next cell for a ghost standing on ``cell``.

    Chasing picks the neighbour closest to the target, fleeing picks the
    farthest. The cell the ghost came from is skipped unless it is the
    only way out. Ties are broken at random.

    Args:
        maze: The maze, used to list the open neighbours.
        dist: A distance map built by ``distance_map``.
        cell: The ghost's current cell, as (x, y).
        came_from: The previous cell, or None if there is none.
        flee: True to move away from the target, False to approach it.
        rng: The random generator used to break ties.

    Returns:
        The chosen neighbour, or ``cell`` itself if there is no
        reachable neighbour.
    """
    options = [n for n in maze.open_neighbors(cell) if dist[n[1]][n[0]] != -1]
    if not options:
        return cell
    if len(options) > 1 and came_from in options:
        options.remove(came_from)
    mode = 1 if flee else -1
    best = max(dist[n[1]][n[0]] * mode for n in options)
    ties = [n for n in options if dist[n[1]][n[0]] * mode == best]
    return rng.choice(ties)
