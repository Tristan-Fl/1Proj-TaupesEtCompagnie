import pygame
from ui.scenes.base_scene import BaseScene


class ModeMenuScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.mode_zoom

        self.__btn_labels = ["CLASSIC", "CUSTOM"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == "CLASSIC":
                        self._director.game_config = {"mode": "classic"}
                        self._director.change_scene("players")
                    elif label == "CUSTOM":
                        self._director.change_scene("custom")
            if self._back_rect.collidepoint(event.pos):
                self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "GAMEMODE")

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._font_btn)

        back_surf = self._font_btn.render("BACK", True, (240, 255, 255))
        self._back_rect, _ = self._utils.display_btn_back(
            screen, self._back_offset, back_surf)