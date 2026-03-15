import pygame
from ui.utils import load_background, draw_background_zoomed
from ui.variable_ui import UIConfig

# Chargement du plateau

class LoadingScene:
    def __init__(self, director):
        self.__director = director
        self.__bg_image = load_background(self.__director.get_screen())

        self.__ui_config = UIConfig()

        # Zoom pour scenes serré
        self.__ZOOM_TARGET = self.__ui_config.loading_zoom

        self.__timer = 0
        self.__phase = "zoom"
        self.__black_alpha = 0
        self.__font = pygame.font.Font(None, 42)
        self.__dot_timer = 0
        self.__dot_count = 0

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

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
                self.__dot_count = (self.__dot_count+1)%4

            if self.__timer >= 60:
                self.__phase = "launch"

        elif self.__phase == "launch":
            self.__director.change_scene("game")

    def draw(self, screen):
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)

        w, h = screen.get_size()

        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        if self.__black_alpha > 0:
            black = pygame.Surface((w, h))
            black.fill((0, 0, 0))
            black.set_alpha(self.__black_alpha)
            screen.blit(black, (0, 0))

        if self.__phase == "wait":
            dots = "." * self.__dot_count
            text = f"Loading{dots}"
            text_surf = self.__font.render(text, True, (180, 180, 200))
            text_rect = text_surf.get_rect(bottomright=(w-50, h-25))
            screen.blit(text_surf, text_rect)
