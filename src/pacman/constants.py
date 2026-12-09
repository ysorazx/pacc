"""Default tunables for the game (no pygame here).

Every value is a default: anything that should be changeable from the
config file is read from there first and falls back to these.
"""

from typing import Final

# Speeds, in cells per second.
PLAYER_SPEED: Final[float] = 6.0
GHOST_SPEED: Final[float] = 5.0
EDIBLE_SPEED_FACTOR: Final[float] = 0.6  # ghost speed multiplier when edible

# Durations, in seconds.
EDIBLE_DURATION: Final[float] = 8.0
GHOST_RESPAWN_DELAY: Final[float] = 5.0
READY_PAUSE: Final[float] = 1.5

# Physics.
MAX_DT: Final[float] = 0.05  # clamp a frame time so nobody skips a wall
COLLISION_DISTANCE: Final[float] = 0.6  # in cells

# Ghost personalities.
PINKY_LOOKAHEAD: Final[int] = 4  # cells ahead of the player
CLYDE_SHY_DISTANCE: Final[int] = 8  # steps; closer than this, he retreats
INKY_CHASE_PROBABILITY: Final[int] = 60  # chance (0-100) that Inky chases

# Progression.
MIN_LEVELS: Final[int] = 10  # the subject asks for at least 10 levels