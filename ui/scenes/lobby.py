import pygame
import pyperclip
from ui.scenes.base_scene import BaseScene


class LobbyScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__connection = False

        self.__btn_texts_host = ["PLAY"]
        self.__btn_rects = []
        self.__btn_offsets_host = [0.0] * len(self.__btn_texts_host)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(mouse_pos):
                    if self._director.get_host():
                        if i == 0:
                            if self.__connection:
                                self._director.change_scene("game")
                            else:
                                self.__btn_texts_host[0] = "Player not connected"

            if self._back_rect.collidepoint(mouse_pos):
                self._director.change_scene("network")
                self._director.set_host(False)

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, f"LOBBY {self._director.get_code()}")

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_texts_host, self.__btn_offsets_host, self._ui_config.font_btn
        )

        self.draw_back_btn(screen, "LEAVE")