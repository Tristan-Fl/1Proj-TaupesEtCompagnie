import random

import pygame
from ui.scenes.base_scene import BaseScene


class LoadingScene(BaseScene):
    """
    Loading transition scene before launching the game.

    Displays a short animated transition with a background zoom,
    a black fade effect and a loading text animation before
    redirecting to the main game scene.

    Attributes:
        __timer (int): Global timer used for scene transitions.
        __phase (str): Current loading phase ("zoom", "black", "wait", "launch").
        __black_alpha (int): Alpha value of the black fade overlay.
        __dot_timer (int): Timer controlling the loading dots animation.
        __dot_count (int): Current number of animated loading dots.
    """
    def __init__(self, director):
        """
        Initializes the loading scene and its animation variables.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__timer = 0
        self.__phase = "zoom"
        self.__black_alpha = 0
        self.__dot_timer = 0
        self.__dot_count = 0

    def handle_event(self, event):
        """
        No interaction is available during the loading scene.

        Args:
            event (pygame.event): Pygame event to process.
        """
        pass

    def update(self):
        """
        Updates the loading animation phases and transitions.

        Phase sequence:
            - "zoom": animated background zoom
            - "black": progressive black fade overlay
            - "wait": loading text animation
            - "launch": starts the game scene
        """
        self.__timer += 1

        if self.__phase == "zoom":
            if self.__timer > 25:
                self.__phase = "black"

        elif self.__phase == "black":
            self.__black_alpha = min(255, self.__black_alpha + 8)
            if self.__black_alpha >= 255:
                self.__phase = "wait"
                self.__timer = 0

        elif self.__phase == "wait":
            self.__dot_timer += 1
            if self.__dot_timer >= 15:
                self.__dot_timer = 0
                self.__dot_count = (self.__dot_count + 1) % 4
            if self.__timer >= random.randint(30, 60):
                self.__phase = "launch"

        elif self.__phase == "launch":
            self._director.set_start(True)
            self._director.change_scene("game")

    def draw(self, screen):
        """
        Draw the loading transition scene.

        Displays the animated background and the loading text
        during the waiting phase.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        w, h = screen.get_size()
        self._utils.zoom_in_background(screen, "BG_cover")


        if self.__phase == "wait":
            text_surf = self._ui_config.font_btn.render(f"{self._director.trad.get_ui_word('loading')} {'.' * self.__dot_count}", True, self._ui_config.text_muted)
            screen.blit(text_surf, text_surf.get_rect(bottomright=(w - 50, h - 25)))