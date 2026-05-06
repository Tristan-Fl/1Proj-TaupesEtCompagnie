import pygame
from ui.scenes.base_scene import BaseScene


class VersionsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.version_zoom

        self.__btn_labels  = ["LOCAL", "NETWORK", "VS AI"]
        self.__btn_rects   = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.game_config["version"] = label.lower()
                    if label == "NETWORK":
                        self._director.change_scene("network_menu")
                        return
                    if self._director.game_config.get("mode") == "classic":
                        self._director.change_scene("orientation")
                    else:
                        self._director.change_scene("loading")
            if self._back_rect.collidepoint(event.pos):
                self._director.change_scene("players")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "VERSION")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._font_btn)

        back_surf = self._font_btn.render("BACK", True, (240, 255, 255))
        self._back_rect, _ = self._utils.display_btn_back(screen, self._back_offset, back_surf)