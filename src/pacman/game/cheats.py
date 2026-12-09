"""Cheat switches for the reviewers (pure Python)."""

from dataclasses import dataclass


@dataclass
class CheatState:
    """Which cheats are on. Nothing has an effect until ``enabled``.

    Attributes:
        enabled: Master switch (toggled with F1 in the game).
        invincible: Ghosts can't hurt the player.
        freeze_ghosts: Ghosts don't move.
        speed_boost: Player speed multiplier.
    """

    enabled: bool = False
    invincible: bool = False
    freeze_ghosts: bool = False
    speed_boost: float = 1.0

    @property
    def is_invincible(self) -> bool:
        """Return True if the player cannot be hurt right now."""
        return self.enabled and self.invincible

    @property
    def is_frozen(self) -> bool:
        """Return True if the ghosts must not move right now."""
        return self.enabled and self.freeze_ghosts

    @property
    def speed_factor(self) -> float:
        """Return the player speed multiplier (1.0 when cheats are off)."""
        return self.speed_boost if self.enabled else 1.0
