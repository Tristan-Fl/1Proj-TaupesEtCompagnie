import pygame
from ui.scenes.base_scene import BaseScene


class CustomBoardsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__board_choices = [3, 4, 5, 6]
        self.__btn_labels = [f"{n} BOARDS" for n in self.__board_choices]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    n = self.__board_choices[i]
                    self._director.game_config = {"mode": "custom", "boards": n}
                    self._director.audio.play_sfx("click")
                    self._director.change_scene("players")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("mode")

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("mode")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, "NUMBER OF BOARDS")

        _ , self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)