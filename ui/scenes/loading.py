import random

import pygame
from ui.scenes.base_scene import BaseScene


class LoadingScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.loading_zoom
        self.__font = pygame.font.Font(None, 42)

        self.__timer = 0
        self.__phase = "zoom"
        self.__black_alpha = 0
        self.__dot_timer = 0
        self.__dot_count = 0

    def handle_event(self, event):
        pass

    def update(self):
        self.__timer += 1

        if self.__phase == "zoom":
            if self.__timer > 25:
                self.__phase = "black"

        elif self.__phase == "black":
            self.__black_alpha = min(255, self.__black_alpha + 8)
            if self.__black_alpha >= 255:
                self.__phase = "wait"
                self.__timer = 0

        elif self.__phase == "wait":
            self.__dot_timer += 1
            if self.__dot_timer >= 15:
                self.__dot_timer = 0
                self.__dot_count = (self.__dot_count + 1) % 4
            if self.__timer >= random.randint(30, 60):
                self.__phase = "launch"

        elif self.__phase == "launch":
            self._director.change_scene("game")

    def draw(self, screen):
        w, h = screen.get_size()
        self._utils.zoom_in_background(screen)

        if self.__black_alpha > 0:
            black = pygame.Surface((w, h))
            black.fill((0, 0, 0))
            black.set_alpha(self.__black_alpha)
            screen.blit(black, (0, 0))

        if self.__phase == "wait":
            text_surf = self.__font.render(f"Loading{'.' * self.__dot_count}", True, (180, 180, 200))
            screen.blit(text_surf, text_surf.get_rect(bottomright=(w - 50, h - 25)))