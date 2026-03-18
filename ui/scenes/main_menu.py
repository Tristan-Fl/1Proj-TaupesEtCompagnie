import pygame
from ui.scenes.base_scene import BaseScene


class MainMenuScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.menu_zoom

        self.__btn_texts = ["PLAY", "THEMES", "SETTINGS", "CREDITS"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_texts)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(mouse_pos):
                    if i == 0:
                        self._director.change_scene("mode")
                    elif i == 1:
                        self._director.change_scene("themes")

                    elif i == 2:
                        self._director.change_scene("settings")
                    elif i == 3:
                        print("credits")  # TODO
            if self._back_rect.collidepoint(mouse_pos):
                self._director.set_running_f()

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "MENU")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_texts, self.__btn_offsets, self._font_btn)

        exit_surf = self._font_btn.render("EXIT", True, (240, 255, 255))
        self._back_rect, _ = self._utils.display_btn_back(screen, self._back_offset, exit_surf)