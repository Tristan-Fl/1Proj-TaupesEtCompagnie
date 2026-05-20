import pygame
from ui.scenes.base_scene import BaseScene


class ThemeScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__theme_names = ["DEFAULT", "AGENTS", ]
        self.__btn_offsets = [0.0] * len(self.__theme_names)
        self.__btn_rects = []

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for name, rect in zip(self.__theme_names, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self._director.game_config["theme"] = name
                    # Reconstruire les paths + recharger les sprites
                    self._ui_config.apply_theme(name)
                    self._utils.reload_assets()

                    #joue la musique liée au theme
                    self._director.audio.play_music(
                        self._ui_config.get_theme_music(name)
                    )
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("main")

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, "THEMES")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__theme_names, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)
