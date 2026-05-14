import pygame
from ui.scenes.base_scene import BaseScene


class SettingsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = ["FULLSCREEN", "LANGUAGE", "VOLUME"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if i == 0:
                        self._utils.toggle_fullscreen()
                    elif i == 1:
                        pass  # TODO
                    elif i == 2:
                        pass  # TODO
            if self._back_rect.collidepoint(event.pos):
                if self._director.get_start():
                    self._director.change_scene("game")
                else:
                    self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "SETTINGS")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)