"""Target-picking strategies for the four ghosts (pure Python)."""

import random
from abc import ABC, abstractmethod

from src.pacman.ai.pathfinder import DistMap
from src.pacman.constants import (
    CLYDE_SHY_DISTANCE,
    INKY_CHASE_PROBABILITY,
    PINKY_LOOKAHEAD,
)
from src.pacman.maze.model import MazeModel
from src.pacman.maze.types import Cell, Direction


class Personality(ABC):
    """Decides which cell a ghost heads for when it is not edible."""

    @abstractmethod
    def pick_target(
        self,
        ghost: Cell,
        home: Cell,
        player: Cell,
        player_dir: Direction | None,
        maze: MazeModel,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> Cell:
        """Return the cell the ghost should walk toward.

        Args:
            ghost: The ghost's current cell.
            home: The ghost's home corner.
            player: The player's current cell.
            player_dir: The player's direction, or None if standing.
            maze: The maze.
            dist_to_player: Distance map built from the player's cell.
            rng: Random generator for the unpredictable ghosts.

        Returns:
            The target cell, always an open cell of the maze.
        """


class ChasePersonality(Personality):
    """Blinky: always heads straight for the player."""

    def pick_target(
        self,
        ghost: Cell,
        home: Cell,
        player: Cell,
        player_dir: Direction | None,
        maze: MazeModel,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> Cell:
        return player


class AmbushPersonality(Personality):
    """Pinky: aims a few cells ahead of the player."""

    def pick_target(
        self,
        ghost: Cell,
        home: Cell,
        player: Cell,
        player_dir: Direction | None,
        maze: MazeModel,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> Cell:
        if player_dir is None:
            return player
        target = player
        for _ in range(PINKY_LOOKAHEAD):
            if maze.is_open(target, player_dir):
                target = player_dir.step(target)
            else:
                break
        return target


class InkyPersonality(Personality):
    """Inky: sometimes chases, otherwise wanders."""

    def pick_target(
        self,
        ghost: Cell,
        home: Cell,
        player: Cell,
        player_dir: Direction | None,
        maze: MazeModel,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> Cell:
        if rng.randint(1, 100) <= INKY_CHASE_PROBABILITY:
            return player

        return rng.choice(maze.corridor_cells())


class ShyPersonality(Personality):
    """Clyde: chases from far away, retreats home when close."""

    def pick_target(
        self,
        ghost: Cell,
        home: Cell,
        player: Cell,
        player_dir: Direction | None,
        maze: MazeModel,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> Cell:
        if dist_to_player[ghost[1]][ghost[0]] < CLYDE_SHY_DISTANCE:
            return home
        return player
