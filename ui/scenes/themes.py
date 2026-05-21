import pygame
from ui.scenes.base_scene import BaseScene


class ThemeScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__theme_names = ["DEFAULT", "AGENTS", ]
        self.__btn_offsets = [0.0] * len(self.__theme_names)
        self.__btn_rects = []

    def go_back(self):
        self._director.audio.play_sfx("click")
        self._director.change_scene("main")

    def activate(self, i):
        self._director.audio.play_sfx("click")
        name = self.__theme_names[i]
        self._director.game_config["theme"] = name
        self._ui_config.apply_theme(name)
        self._utils.reload_assets()
        self._director.audio.play_music(self._ui_config.get_theme_music(name))


    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self.activate(i)
                if self._back_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self._director.change_scene("main")

        if self.nav_key(event, len(self.__theme_names)):
            self.activate(self._selected_index)

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word("themes"))

        _, self.__btn_rects = self._utils.display_btn(screen, self.__theme_names, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)
