import pygame
from pathlib import Path


class Text:
    def __init__(
        self, text, font_path: Path | None = None, color=(255, 255, 255), b_g_c=None
    ):
        self.text = text
        self.font_path = font_path
        self.color = color
        self.text_surface = None
        self.font = None
        self.b_g_c = b_g_c

    def get_text_s_w_h_f(self, w, max_h):
        size = 1
        text_w = 1
        text_h = 1
        if max_h:
            while text_h < max_h:
                font = pygame.Font(self.font_path, size)
                text_w, text_h = font.size(self.text)
                size += 1
        else:
            while text_w < w:
                font = pygame.Font(self.font_path, size)
                text_w, text_h = font.size(self.text)
                size += 1
        self.font = font
        return (size, text_w, text_h, font)

    def _get_text_surface(self, w, max_h):
        if not self.font:
            _, __, ___, self.font = self.get_text_s_w_h_f(w, max_h)
        return self.font.render(self.text, True, self.color, self.b_g_c)

    def draw(self, surface: pygame.Surface, w_text, max_h_text, x, y):
        if not self.text_surface:
            self.text_surface = self._get_text_surface(w_text, max_h_text)
        if max_h_text:
            b_w = surface.get_width()
            b_h = surface.get_height()
            t_w = self.text_surface.get_width()
            t_h = self.text_surface.get_height()
            x = (b_w / 2) - (t_w / 2)
            y = (b_h / 2) - (t_h / 3)
        surface.blit(self.text_surface, (x, y))


class Button:
    def __init__(self, w, h, x, y, t, t_c, font_path, b_c1, b_c2, b_c3, trans=None):
        self.w = w
        self.h = h
        self.x = x
        self.y = y
        self.b_c1 = b_c1
        self.b_c2 = b_c2
        self.b_c3 = b_c3
        self.button_surface = pygame.Surface((w, h), pygame.SRCALPHA)
        self.button_text = Text(t, font_path, t_c)
        self.mouse_inside = False
        self.mouse_clicked = False
        self.flag = True
        self.text_h = None
        self.text_w = None
        self.text_x = 0
        self.text_y = 0
        self.transparent = trans

    def mouse_is_inside(self, mx, my, tab_x, tab_y):
        x = self.x + tab_x
        y = self.y + tab_y
        left = x
        right = x + self.w
        top = y
        bottom = y + self.h
        return left <= mx <= right and top <= my <= bottom

    def draw(self, surface: pygame.Surface):
        color = self.b_c1
        if self.mouse_inside:
            color = self.b_c2
            if self.mouse_clicked:
                color = self.b_c3
        if self.transparent:
            color = list(color)
            color.append(self.transparent)
            color = tuple(color)
            self.button_surface.fill(color)
        else:
            self.button_surface.fill(color)
        self.text_h = self.h * 2
        if not self.text_h:
            _, self.text_w, self.text_h, _ = self.button_text.get_text_s_w_h_f(
                self.w / 2, self.h
            )
        self.button_text.draw(
            self.button_surface, self.text_w, self.text_h - (self.text_h / 1.55), 0, 0
        )
        surface.blit(self.button_surface, (self.x, self.y))

    def window_size_update(self, w, h, x, y):
        self.button_surface = pygame.Surface((w, h))
        self.w = w
        self.h = h
        self.x = x
        self.y = y
