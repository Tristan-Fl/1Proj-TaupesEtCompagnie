import pygame
from ui.scenes.base_scene import BaseScene


class LevelAI(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = [self._director.trad.get_ui_word('easy'), self._director.trad.get_ui_word('medium'), self._director.trad.get_ui_word('hard')]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == self._director.trad.get_ui_word('easy'):
                        self._director.game_config["ai"] = "easy"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("mode")
                    if label == self._director.trad.get_ui_word('medium'):
                        self._director.game_config["ai"] = "medium"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("mode")
                    elif label == self._director.trad.get_ui_word('hard'):
                        self._director.game_config["ai"] = "hard"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("mode")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if not self._director.get_host():
                    self._director.change_scene("version")
                elif self._director.get_host():
                    self._director.change_scene("mode")
                else:
                    self._director.set_host(False)
                    self._director.change_scene("version")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('setting_ai'))

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)