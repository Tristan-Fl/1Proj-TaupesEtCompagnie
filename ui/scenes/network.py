import pygame
from ui.scenes.base_scene import BaseScene


class NetworkScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = ["HOST", "JOIN"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.game_config["network_action"] = label.lower()

                    if label == "HOST":
                        print("HOST")
                    elif label == "JOIN":
                        print("JOIN")

            if self._back_rect.collidepoint(event.pos):
                self._director.change_scene("version")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "NETWORK")

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn
        )

        self.draw_back_btn(screen)