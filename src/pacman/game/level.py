"""One maze, one attempt: the state of the board."""

import random

from src.pacman.ai.pathfinder import DistMap, distance_map
from src.pacman.ai.personalities import (
    AmbushPersonality,
    ChasePersonality,
    InkyPersonality,
    ShyPersonality,
)
from src.pacman.constants import (
    COLLISION_DISTANCE,
    EDIBLE_DURATION,
    GHOST_RESPAWN_DELAY,
    MAX_DT,
    PLAYER_SPEED,
    READY_PAUSE,
)
from src.pacman.entities.ghost import Ghost, GhostMode
from src.pacman.entities.player import Player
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
from src.pacman.maze.model import MazeModel
from src.pacman.maze.types import Cell


def find_start(maze: MazeModel) -> Cell:
    """Return the start cell: the middle of the maze, or the nearest open one."""
    # 1st cell is (0, 0).

    cx, cy = (maze.width - 1) // 2, (maze.height - 1) // 2
    if not maze.is_sealed((cx, cy)):
        return (cx, cy)
    # Another maze package may seal it: take the nearest open cell.("42" misplaced)
    return min(maze.corridor_cells(), key=lambda c: (c[0] - cx) ** 2 + (c[1] - cy) ** 2)

class Level:
    """The board for one level.

    Attributes:
        maze: The maze. 
        start: The player's start / respawn cell.
        player: The player.
        ghosts: The 4 ghosts, one per corner.
        pacgums: Cells that still hold a pacgum.
        super_pacgums: Cells that still hold a super-pacgum.
        time_left: Seconds left on the level timer.
        ready_left: Seconds of "READY" pause where nothing moves.
        dist_to_player: Distance map from the player's cell.
        last_player_cell: Where the player was last frame, to know when
            ``dist_to_player`` must be rebuilt.
        rng: Random generator shared by the ghosts.
    """

    def __init__(self, maze: MazeModel, time_limit: float,
                 rng: random.Random) -> None:
        """Build the board: player, ghosts, pellets and timers."""
        self.maze: MazeModel = maze # basiclly the list of walls wraped in a class
        
        self.rng: random.Random = rng 
        # rng is a random number generator shared by the ghosts, so they can make random decisions

        # The player starts in the middle (nearest open cell).
        self.start: Cell = find_start(maze)
        self.player: Player = Player(self.start)

        # corners() order: top-left, top-right, bottom-left, bottom-right.
        top_left, top_right, bottom_left, bottom_right = maze.corners()
        self.ghosts: list[Ghost] = [
            Ghost("Inky", top_left, InkyPersonality()),
            Ghost("Clyde", top_right, ShyPersonality()),
            Ghost("Pinky", bottom_left, AmbushPersonality()),
            Ghost("Blinky", bottom_right, ChasePersonality()),
        ]

        # Pellets are plain sets of cells, one big dot in each corner.
        self.super_pacgums: set[Cell] = set(maze.corners())
        self.pacgums: set[Cell] = (set(maze.corridor_cells())
                                   - self.super_pacgums - {self.start})

        # Timers and the distance map shared by all ghosts.
        self.time_left: float = time_limit
        self.ready_left: float = READY_PAUSE
        self.last_player_cell: Cell = self.start
        self.dist_to_player: DistMap = distance_map(maze, self.start)

    def update(self, dt: float, cheats: CheatState) -> list[GameEvent]:
        """Advance the level by ``dt`` seconds.

        Args:
            dt: Time since the last frame, in seconds.(usually 1/60 s)
            cheats: The current cheat switches.

        Returns:
            The events that happened during this step.
        """
        events: list[GameEvent] = []
        dt = min(dt, MAX_DT)  # long frame are clamped so that nobody skips a wall

        # I. READY pause: nothing moves, the timer doesn't run
        if self.ready_left > 0:
            self.ready_left -= dt
            return events
            #empty list, no events yet.(pause wait , duh)

        # II. Level timer: only reported, not used to stop the game.
        self.time_left -= dt #deduct dt from the time left, if it reaches 0, the level is over(hadi bayna hir bit nzidha hhh)
        if self.time_left <= 0:
            self.time_left = 0.0
            events.append(TimeUp())
            return events

        # III. Player moves (nha we re-read the speed so the cheat is instant) 
        self.player.speed = PLAYER_SPEED * cheats.speed_factor
        self.player.update(dt, self.maze)
        cell = self.player.cell

        # IV. Eat pellets
        if cell in self.pacgums:
            self.pacgums.discard(cell)
            events.append(PacgumEaten(cell))
        if cell in self.super_pacgums:
            self.super_pacgums.discard(cell)
            events.append(SuperPacgumEaten(cell))
            for ghost in self.ghosts:
                ghost.make_edible(EDIBLE_DURATION)

        # V. Win check
        if not self.pacgums and not self.super_pacgums:
            events.append(LevelCleared())
            return events

        # VI. Rebuild the shared distance map only if the player moved
        if cell != self.last_player_cell:
            self.dist_to_player = distance_map(self.maze, cell)
            self.last_player_cell = cell

        # VII. Ghosts move (skipped entirely while frozen)
        if not cheats.is_frozen:
            for ghost in self.ghosts:
                ghost.update(dt, self.maze, cell, self.player.direction,
                             self.dist_to_player, self.rng)

        # VIII. Collisions between the player and each ghost
        for ghost in self.ghosts:
            if ghost.mode is GhostMode.EATEN or not self._collides(ghost):
                continue
            if ghost.mode is GhostMode.EDIBLE:
                ghost.on_eaten(GHOST_RESPAWN_DELAY)
                events.append(GhostEaten(ghost.name))
            elif not cheats.is_invincible:
                events.append(PlayerHit(ghost.name))
                self._reset_after_hit()
                break  # one hit per frame

        return events

    def _collides(self, ghost: Ghost) -> bool:
        """Return True if ``ghost`` is touching the player."""
        px, py = self.player.pos
        gx, gy = ghost.pos
        
        close = (px - gx) ** 2 + (py - gy) ** 2 < COLLISION_DISTANCE ** 2
        # Two entities crossing on the same edge can swap cells between
        # frames without ever being "close" at a frame boundary.
        # if they are swaping cells, we consider them colliding as well.
        swapped = (self.player.cell == ghost.next_cell
                   and ghost.cell == self.player.next_cell)
        return close or swapped

    def _reset_after_hit(self) -> None:
        """Send everyone back to their start and start the READY pause."""
        self.player.reset(self.start)
        for ghost in self.ghosts:
            ghost.respawn()
        self.ready_left = READY_PAUSE
        # Keep the cached distance map in sync with the new position.
        self.last_player_cell = self.start
        self.dist_to_player = distance_map(self.maze, self.start)

    def clear_pellets(self) -> None:
        """Remove every pellet (cheat: the next update clears the level)."""
        self.pacgums.clear()
        self.super_pacgums.clear()