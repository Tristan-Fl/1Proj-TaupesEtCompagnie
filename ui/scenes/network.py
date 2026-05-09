import pygame
import pyperclip
from ui.scenes.base_scene import BaseScene


class NetworkScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__code = 12345

        self.__input_code = ""
        self.__input_active = False

        self.__btn_labels = ["HOST", "CODE : "]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

        # Miss
        self.__error_timer = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    if label == "HOST":
                        self._director.game_config["network_action"] = "host"
                        self._director.change_scene("mode")
                        self._director.set_host(True)
                    elif i == 1:
                        self.__input_active = True

            if self._back_rect.collidepoint(event.pos):
                self._director.set_host(False)
                self._director.change_scene("version")

        if event.type == pygame.KEYDOWN and self.__input_active:
            if event.key == pygame.K_RETURN and self.__input_code:
                if int(self.__input_code) == self.__code:
                    self._director.game_config["network_action"] = "join"
                    self._director.game_config["join_code"] = self.__input_code
                    self.__input_active = False
                    self._director.change_scene("lobby")
                else:
                    self.__btn_labels[1] = "CODE : Error"
                    self.__input_code = ""
                    self.__input_active = False
                    self.__error_timer = pygame.time.get_ticks()

            elif event.key == pygame.K_BACKSPACE:
                self.__input_code = self.__input_code[:-1]
            elif event.unicode.isdigit() and len(self.__input_code) < 5:
                self.__input_code += event.unicode

            if not self.__error_timer:
                self.__btn_labels[1] = "CODE : " + self.__input_code

    def draw(self, screen):
        if self.__error_timer and pygame.time.get_ticks() - self.__error_timer > 1500:
            self.__btn_labels[1] = "CODE : "
            self.__error_timer = 0

        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "NETWORK")

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn
        )

        self.draw_back_btn(screen)