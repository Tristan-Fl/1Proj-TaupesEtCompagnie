import pygame


class BaseScene:
    def __init__(self, director):
        self._director  = director
        self._ui_config = director.ui_config
        self._utils     = director.utils
        self._font_btn  = pygame.font.Font(None, 42)
        self._ZOOM_TARGET = 1.0

        # Bouton BACK/EXIT
        self._back_offset = 0.0
        self._back_rect   = pygame.Rect(0, 0, 0, 0)

    def get_zoom_target(self):
        return self._ZOOM_TARGET

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, screen):
        pass