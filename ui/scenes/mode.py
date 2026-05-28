import pygame
from ui.scenes.base_scene import BaseScene


class ModeMenuScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = [self._director.trad.get_ui_word('classic'),self._director.trad.get_ui_word('custom')]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def go_back(self):
        self._director.audio.play_sfx("click")
        if not self._director.get_host():
            self._director.change_scene("version")
        else:
            self._director.set_host(False)
            self._director.change_scene("network")

    def activate(self, i):
        label = self.__btn_labels[i]
        if label == self._director.trad.get_ui_word('classic'):
            self._director.change_scene("players")
        elif label == self._director.trad.get_ui_word('custom'):
            self._director.change_scene("custom")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == self._director.trad.get_ui_word('classic'):
                        self._director.game_config["mode"] = "classic"
                        self._director.game_config["boards"] = 4
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("players")
                    elif label == self._director.trad.get_ui_word('custom'):
                        self._director.game_config["mode"] = "custom"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("custom")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if not self._director.get_host():
                    self._director.change_scene("version")
                else:
                    self._director.set_host(False)
                    self._director.change_scene("network")

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            if not self._director.get_host():
                self._director.change_scene("version")
            else:
                self._director.set_host(False)
                self._director.change_scene("network")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('game_mode'))

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)