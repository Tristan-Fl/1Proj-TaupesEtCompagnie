import pygame
from ui.scenes.base_scene import BaseScene


class SettingsScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.settings_zoom
        self.__font_info = pygame.font.Font(None, 32)

        self.__btn_labels = ["FULLSCREEN"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos) and label == "FULLSCREEN":
                    self._utils.toggle_fullscreen()
            if self._back_rect.collidepoint(event.pos):
                self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "SETTINGS")

        cfg = self._ui_config
        cfg.w, cfg.h = screen.get_size()

        # Options statiques (placeholders)
        for i, text in enumerate(["Language : Français", "Volume : 75%"]):
            surf = self.__font_info.render(text, True, (200, 220, 255))
            screen.blit(surf, (cfg.margin_left, int(cfg.h * 0.35) + i * 50))

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._font_btn)

        back_surf = self._font_btn.render("BACK", True, (240, 255, 255))
        self._back_rect, _ = self._utils.display_btn_back(
            screen, self._back_offset, back_surf)