import pygame
from .utils import load_background, draw_background_zoomed

# Chargement du plateau

class loading_scene:
    ZOOM_TARGET = 4

    def __init__(self, director):
        self.director = director
        self._bg_image = load_background(self.director.screen)
        self._timer = 0
        self._phase = "zoom"
        self._black_alpha = 0
        self._font = pygame.font.Font(None, 42)
        self._dot_timer = 0
        self._dot_count = 0

    def handle_event(self, event):
        pass

    def update(self):
        self._timer += 1

        if self._phase == "zoom":
            if self._timer > 25:
                self._phase = "black"

        elif self._phase == "black":
            self._black_alpha = min(255, self._black_alpha + 8)
            if self._black_alpha >= 255:
                self._phase = "wait"
                self._timer = 0

        elif self._phase == "wait":
            self._dot_timer += 1
            if self._dot_timer >= 15:
                self._dot_timer = 0
                self._dot_count = (self._dot_count+1)%4

            if self._timer >= 60:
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

        if self._phase == "wait":
            dots = "." * self._dot_count
            text = f"Loading{dots}"
            text_surf = self._font.render(text, True, (180, 180, 200))
            text_rect = text_surf.get_rect(bottomright=(w-50, h-25))
            screen.blit(text_surf, text_rect)
