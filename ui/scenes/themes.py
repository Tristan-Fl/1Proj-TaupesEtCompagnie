import pygame
from ui.scenes.base_scene import BaseScene


class ThemeScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.theme_zoom

        self.__theme_names = ["DEFAULT", "AGENTS", "SPY", ]
        self.__btn_offsets = [0.0] * len(self.__theme_names)
        self.__btn_rects = []

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in zip(self.__theme_names, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.game_config["theme"] = name
                    # Reconstruire les paths + recharger les sprites
                    self._ui_config.asset_files = self._ui_config.get_asset_files(name)
                    self._utils.reload_assets()
            if self._back_rect.collidepoint(event.pos):
                self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "THEMES")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__theme_names, self.__btn_offsets, self._font_btn)

        back_surf = self._font_btn.render("BACK", True, (240, 255, 255))
        self._back_rect, _ = self._utils.display_btn_back(screen, self._back_offset, back_surf)
