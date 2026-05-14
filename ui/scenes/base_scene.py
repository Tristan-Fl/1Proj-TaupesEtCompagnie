import pygame


class BaseScene:
    def __init__(self, director):
        self._director  = director
        self._ui_config = director.ui_config
        self._utils = director.utils

        # Bouton BACK/EXIT
        self._back_offset = 0.0
        self._back_rect   = pygame.Rect(0, 0, 0, 0)

    def draw_back_btn(self, screen, label="BACK"):
        surf = self._ui_config.font_btn.render(label, True, (240, 255, 255))
        self._back_rect, _, self._back_offset = self._utils.display_btn_back(screen, self._back_offset, surf)

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, screen):
        pass