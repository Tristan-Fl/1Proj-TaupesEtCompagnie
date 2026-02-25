import pygame
from .utils import load_background, draw_background_zoomed


class loading_scene:
    ZOOM_TARGET = 4

    def __init__(self, director):
        self.director = director
        self._bg_image = load_background(self.director.screen)
        self._timer = 0
        self._phase = "zoom"
        self._black_alpha = 0

    def handle_event(self, event):
        pass

    def update(self):
        self._timer += 1
        if self._phase == "zoom":
            if self._timer > 50:
                self._phase = "black"

        elif self._phase == "black":
            self._black_alpha = min(255, self._black_alpha + 8)
            if self._black_alpha >= 255:
                self._phase = "launch"

        elif self._phase == "launch":
            from .game_menu import game_scene
            self.director.change_scene(game_scene)

    def draw(self, screen):
        if self._bg_image.get_size() != screen.get_size():
            self._bg_image = load_background(screen)

        w, h = screen.get_size()

        draw_background_zoomed(screen, self._bg_image, self.director.current_zoom)

        if self._black_alpha > 0:
            black = pygame.Surface((w, h))
            black.fill((0, 0, 0))
            black.set_alpha(self._black_alpha)
            screen.blit(black, (0, 0))
