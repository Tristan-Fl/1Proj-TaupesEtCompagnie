import pygame
from ui.scenes.base_scene import BaseScene


class PlayersScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__player_choices = [2, 3, 4]
        self.__btn_labels = [f"{n} {self._director.trad.get_ui_word("players")}" for n in self.__player_choices]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def go_back(self):
        self._director.audio.play_sfx("click")
        if self._director.game_config.get("mode") == self._director.trad.get_ui_word("classic"):
            self._director.change_scene("mode")
        else:
            self._director.change_scene("custom")

    def activate(self, i):
        self._director.game_config["players"] = self.__player_choices[i]
        self._director.change_scene("orientation")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self._director.game_config["players"] = self.__player_choices[i]
                    self._director.change_scene("orientation")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if self._director.game_config.get("mode") == self._director.trad.get_ui_word("classic"):
                    self._director.change_scene("mode")
                else:
                    self._director.change_scene("custom")

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            if self._director.game_config.get("mode") == self._director.trad.get_ui_word("classic"):
                self._director.change_scene("mode")
            else:
                self._director.change_scene("custom")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word("players"))

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)