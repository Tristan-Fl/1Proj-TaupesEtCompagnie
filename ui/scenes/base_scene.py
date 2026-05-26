import pygame


class BaseScene:
    def __init__(self, director):
        self._director  = director
        self._ui_config = director.ui_config
        self._utils = director.utils

        # Bouton BACK/EXIT
        self._back_offset = 0.0
        self._back_rect   = pygame.Rect(self._ui_config.black_color_0)

        self._selected_index = -1

    def nav_key(self, event, count: int) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self._selected_index = -1

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self._selected_index = (self._selected_index - 1) % count
                self._director.audio.play_sfx("hover")
            elif event.key == pygame.K_DOWN:
                self._selected_index = (self._selected_index + 1) % count
                self._director.audio.play_sfx("hover")
            elif event.key == pygame.K_RETURN and self._selected_index >= 0:
                self._director.audio.play_sfx("click")
                return True

        return False

    def draw_back_btn(self, screen, label=None):
        if label is None:
            label = self._director.trad.get_ui_word('back')
        surf = self._ui_config.font_btn.render(label, True, self._director.ui_config.white_color_100)
        self._back_rect, _, self._back_offset = self._utils.display_btn_back(screen, self._back_offset, surf)

    def handle_event(self, event):
        pass

    def update(self):
        pass

    def draw(self, screen):
        pass