import pygame


class Wall:
    def __init__(self, cell_d, wall, c):
        self.w = cell_d
        self.h = cell_d
        self.x = 0
        self.y = 0
        self.c = c
        if wall == 1 or wall == 4:
            self.h = cell_d / 10
            if wall == 4:
                self.y = cell_d - self.h
        elif wall == 2 or wall == 8:
            self.w = cell_d / 10
            if wall == 2:
                self.x = cell_d - self.w
        self.wall_surface = pygame.Surface((self.w, self.h))

    def draw(self, cell_surface: pygame.Surface):
        self.wall_surface.fill(self.c)
        cell_surface.blit(self.wall_surface, (self.x, self.y))


class Cell:
    def __init__(self, cell_d, x, y, value, c):
        self.cell_d = cell_d
        self.x = x
        self.y = y
        self.value = value
        self.c = c
        self.cell_surface = pygame.Surface((self.cell_d, self.cell_d), pygame.SRCALPHA)
        self.walls: list[Wall] = self.make_walls()

    def make_walls(self):
        v = self.value
        lst = [1, 2, 4, 8]
        walls = []
        for i in lst:
            if v & i:
                walls.append(Wall(self.cell_d, i, self.c))
        return walls

    def draw(self, maze_surface: pygame.Surface):
        if len(self.walls) == 4:
            self.cell_surface.fill((14, 18, 65))
        for wall in self.walls:
            wall.draw(self.cell_surface)
        maze_surface.blit(self.cell_surface, (self.x, self.y))


class MazeSurface:
    def __init__(self, w, h, x, y, bot_ban_h, cell_d, the_2d_list, c):
        self.w = w
        self.h = h
        self.x = x
        self.y = y
        self.bot_ban_h = bot_ban_h
        self.cell_d = cell_d
        self.maze_surface = pygame.Surface((w, h + self.bot_ban_h))
        self.the_2d_list = the_2d_list
        self.c = c
        self.maze_cells = self.make_cells()

    def make_cells(self):
        maze_cells = []
        y = 0
        for lst in self.the_2d_list:
            line_cells = []
            x = 0
            for v in lst:
                line_cells.append(Cell(self.cell_d, x, y, v, self.c))
                x += self.cell_d - (self.cell_d / 10)
            y += self.cell_d - (self.cell_d / 10)
            maze_cells.append(line_cells)
        return maze_cells

    def draw(self, tab_surface: pygame.Surface):
        self.maze_surface.fill((15, 40, 50))
        for line in self.maze_cells:
            for cell in line:
                cell.draw(self.maze_surface)
        tab_surface.blit(self.maze_surface, (self.x, self.y))
