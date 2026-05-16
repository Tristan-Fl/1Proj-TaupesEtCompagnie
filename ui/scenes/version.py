import pygame
from ui.scenes.base_scene import BaseScene

class VersionsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels  = ["LOCAL", "NETWORK", "AI"]
        self.__btn_rects   = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self._director.game_config["version"] = label.lower()
                    if label == "LOCAL":
                        self._director.change_scene("mode")
                        return
                    elif label == "NETWORK":
                        self._director.change_scene("network")
                        return
                    elif label == "AI":
                        self._director.change_scene("mode")
                        return
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.set_host(False)
                self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "VERSION")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)