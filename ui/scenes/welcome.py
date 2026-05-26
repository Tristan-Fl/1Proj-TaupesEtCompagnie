import pygame
from ui.scenes.base_scene import BaseScene


class WelcomeScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self.__text_font = pygame.font.Font(None, 32)
        self.__alpha = 0.0

    def handle_event(self, event):
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self._director.audio.play_sfx("click")
            self._director.change_scene("main")
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.set_running_f()

    def update(self):
        self.__alpha = (self.__alpha + 1.5) % 255

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_cover")

        w, h = screen.get_size()

        title_surf = self._ui_config.font_title.render(self._director.trad.get_ui_word('TPC'), True, self._director.ui_config.white_color_100)
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, int(h * 0.35))))

        msg_surf = self.__text_font.render(self._director.trad.get_ui_word('press_key_to_enter'), True, self._director.ui_config.white_color_100)
        msg_surf.set_alpha(int(self.__alpha))
        screen.blit(msg_surf, msg_surf.get_rect(center=(w // 2, int(h * 0.93))))