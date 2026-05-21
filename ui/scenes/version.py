import pygame
from ui.scenes.base_scene import BaseScene

class VersionsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels  = [self._director.trad.get_ui_word("local"), self._director.trad.get_ui_word("network"), self._director.trad.get_ui_word("ai")]
        self.__btn_rects   = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def activate(self, i):
        label = self.__btn_labels[i]
        if label == self._director.trad.get_ui_word("local"):
            self._director.change_scene("mode")
        elif label == self._director.trad.get_ui_word("network"):
            self._director.change_scene("network")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if label == self._director.trad.get_ui_word("local"):
                        self._director.game_config["version"] = "local"
                        self._director.change_scene("mode")
                        return
                    elif label == self._director.trad.get_ui_word("network"):
                        self._director.game_config["version"] = "network"
                        self._director.change_scene("network")
                        return
                    elif label == self._director.trad.get_ui_word("ai"):
                        self._director.game_config["version"] = "ai"
                        self._director.change_scene("ai")
                        return
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.set_host(False)
                self._director.change_scene("main")

        elif self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.set_host(False)
            self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word("versions"))

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)