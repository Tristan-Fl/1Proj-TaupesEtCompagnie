import pygame
from ui.scenes.base_scene import BaseScene
from gameLogic.ai.base_ai import BaseAI


class LevelAI(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_labels = ["Easy", "Medium", "Hard"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == "Easy":
                        self._director.audio.play_sfx("click")
                        self._director.set_ai_level(label[0])
                        self._director.change_scene("mode")
                    if label == "Medium":
                        self._director.audio.play_sfx("click")
                        self._director.set_ai_level(label[1])
                        self._director.change_scene("mode")
                    elif label == "Hard":
                        self._director.audio.play_sfx("click")
                        self._director.set_ai_level(label[2])
                        self._director.change_scene("mode")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if not self._director.get_host():
                    self._director.change_scene("version")
                elif self._director.get_host():
                    self._director.change_scene("mode")
                else:
                    self._director.set_host(False)
                    self._director.change_scene("version")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "SETTING AI")

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)