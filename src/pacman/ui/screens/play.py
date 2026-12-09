import pygame

from src.pacman.config.models import Data
from src.pacman.game.session import GameSession
from src.pacman.maze.model import MazeModel
from src.pacman.maze.types import Direction
from src.pacman.ui.maze_renderer import MazeSurface

MOVE_KEYS = {
    pygame.K_UP: Direction.UP,
    pygame.K_w: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_s: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_a: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
    pygame.K_d: Direction.RIGHT,
}


class GameTab:
    def __init__(self, window_w: int, window_h: int, data: Data) -> None:
        self.tab_w = window_w
        self.tab_h = window_h
        self.data: Data = data
        self.session: GameSession | None = None
        self.maze: MazeSurface | None = None

    def build_renderer(self, maze: MazeModel) -> None:
        """Build/rebuild Youness's MazeSurface from the session's MazeModel."""
        self.the_level_w = maze.width
        self.the_level_h = maze.height
        self.maze_2d_list = maze.walls
        self.bot_ban_h = self.tab_h / 20
        cell_w = self.tab_w / self.the_level_w
        cell_h = (self.tab_h - self.bot_ban_h) / self.the_level_h
        if cell_w > cell_h:
            self.cell_d = cell_h + (cell_h / 10)
        else:
            self.cell_d = cell_w + (cell_w / 10)
        wall_w = self.cell_d / 10
        self.wm = ((self.cell_d - wall_w) * self.the_level_w) + wall_w
        self.hm = ((self.cell_d - wall_w) * self.the_level_h) + wall_w
        self.xm = (self.tab_w - self.wm) / 2
        self.ym = (self.tab_h - (self.hm + self.bot_ban_h)) / 2
        self.maze = MazeSurface(
            self.wm,
            self.hm,
            self.xm,
            self.ym,
            self.bot_ban_h,
            self.cell_d,
            self.maze_2d_list,
            (255, 255, 255),
        )

    def start_new_game(self) -> None:
        """Create a fresh GameSession and render level 1."""
        self.session = GameSession(self.data)
        self.build_renderer(self.session.level.maze)

    def handle_key(self, key: int) -> None:
        """Forward movement keys to the player."""
        if self.session is None:
            return
        if key in MOVE_KEYS:
            self.session.level.player.set_wanted(MOVE_KEYS[key])

    def update(self, dt: float) -> None:
        """Advance the session and rebuild the maze when advancing levels."""
        if self.session is None:
            return
        before = self.session.level_index
        self.session.update(dt)
        if self.session.level_index != before and not self.session.is_victory:
            self.build_renderer(self.session.level.maze)

    def draw(self, surface: pygame.Surface) -> None:
        if self.maze is not None:
            self.maze.draw(surface)

    # I DONT KNOW ANYTHING ABOUT PYGAME RAH HIR 3TIT L FILE DYAL L AI GOLT LIH SHOF ASH DIR O DAR HHHH
    # NTEGRA 2 METHODS  DYAL UPDATE O START_NEW_GAME 7IT HOMA 3NDHOM 3LA9A B BACKEND DYALI
