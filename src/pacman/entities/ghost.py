"""The ghosts: entities with a mode and a personality (pure Python)."""

import random
from enum import Enum

from src.pacman.ai.pathfinder import DistMap, best_neighbor, distance_map
from src.pacman.ai.personalities import Personality
from src.pacman.constants import EDIBLE_SPEED_FACTOR, GHOST_SPEED
from src.pacman.entities.entity import Entity
from src.pacman.maze.model import MazeModel
from src.pacman.maze.types import Cell, Direction


class GhostMode(Enum):
    """What a ghost is currently doing."""

    NORMAL = "normal"  # hunting the player
    EDIBLE = "edible"  # fleeing, can be eaten
    EATEN = "eaten"  # hidden, waiting to respawn


class Ghost(Entity):
    """One ghost.

    Attributes:
        name: Display name (Blinky, Pinky, Inky, Clyde).
        home: Its corner, where it starts and respawns.
        personality: Decides its target while in NORMAL mode.
        came_from: The cell it left last, to avoid U-turns.
        mode: Current GhostMode.
        edible_left: Seconds of edibility remaining.
        respawn_left: Seconds until it respawns when EATEN.
    """

    def __init__(
        self,
        name: str,
        home: Cell,
        personality: Personality,
        speed: float = GHOST_SPEED,
    ) -> None:
        """Create a ghost standing on its home corner."""
        super().__init__(home, speed)
        self.name: str = name
        self.home: Cell = home
        self.personality: Personality = personality
        self.base_speed: float = speed  # normal speed, restored later
        self.came_from: Cell | None = None
        self.mode: GhostMode = GhostMode.NORMAL
        self.edible_left: float = 0.0
        self.respawn_left: float = 0.0

    def make_edible(self, seconds: float) -> None:
        """Turn edible for ``seconds``; ignored if EATEN."""
        # A hidden ghost can't become edible.
        if self.mode is GhostMode.EATEN:
            return
        # Calling this again (second pellet) just resets the timer.
        self.mode = GhostMode.EDIBLE
        self.edible_left = seconds
        self.speed = self.base_speed * EDIBLE_SPEED_FACTOR  # slower

    def on_eaten(self, respawn_delay: float) -> None:
        """Get eaten: hide, stop, and start the respawn timer."""
        self.mode = GhostMode.EATEN
        self.respawn_left = respawn_delay
        self.speed = 0.0
        # Stand still where it is, so it doesn't stay half-way on an edge.
        self.next_cell = self.cell
        self.progress = 0.0

    def respawn(self) -> None:
        """Go back to the home corner as a NORMAL ghost."""
        self.mode = GhostMode.NORMAL
        self.cell = self.home
        self.next_cell = self.home
        self.progress = 0.0
        self.speed = self.base_speed
        self.came_from = None  # no stale "last cell" to avoid
        self.edible_left = 0.0
        self.respawn_left = 0.0

    def tick(self, dt: float) -> None:
        """Count down the edible and respawn timers."""
        if self.mode is GhostMode.EDIBLE:
            self.edible_left -= dt
            if self.edible_left <= 0:
                # Edibility is over: back to hunting at full speed.
                self.mode = GhostMode.NORMAL
                self.speed = self.base_speed
        elif self.mode is GhostMode.EATEN:
            self.respawn_left -= dt
            if self.respawn_left <= 0:
                self.respawn()

    def decide(
        self,
        maze: MazeModel,
        player: Cell,
        player_dir: Direction | None,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> None:
        """Choose ``next_cell`` using the current mode."""
        # A hidden ghost doesn't move at all.
        if self.mode is GhostMode.EATEN:
            return

        if self.mode is GhostMode.EDIBLE:
            # Fleeing: reuse the player's distance map, no new BFS.
            # flee=True makes best_neighbor take the LARGEST distance.
            dist = dist_to_player
            flee = True
        else:
            # Hunting: the personality picks a destination...
            target = self.personality.pick_target(
                self.cell, self.home, player, player_dir, maze, dist_to_player, rng
            )
            # ...and we need a distance map to that destination.
            if target == player:
                dist = dist_to_player  # already have it, reuse
            else:
                dist = distance_map(maze, target)  # new target, new BFS
            flee = False

        # One step: the best open neighbour according to that map.
        nxt = best_neighbor(maze, dist, self.cell, self.came_from, flee, rng)
        if nxt != self.cell:
            # Remember the cell we leave, so we don't U-turn into it.
            self.came_from = self.cell
            self.next_cell = nxt

    def update(
        self,
        dt: float,
        maze: MazeModel,
        player: Cell,
        player_dir: Direction | None,
        dist_to_player: DistMap,
        rng: random.Random,
    ) -> None:
        """Advance the ghost by ``dt`` seconds."""
        # 1. Timers first (may end edibility or trigger a respawn).
        self.tick(dt)

        # 2. A hidden ghost does nothing else.
        if self.mode is GhostMode.EATEN:
            return

        # 3. Standing still (just spawned or was blocked): pick a step.
        if self.next_cell == self.cell:
            self.decide(maze, player, player_dir, dist_to_player, rng)

        # 4. Move; on arrival, pick the next step.
        if self.advance(dt):
            self.decide(maze, player, player_dir, dist_to_player, rng)
