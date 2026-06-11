import pygame
from ui.scenes.base_scene import BaseScene


class LevelAI(BaseScene):
    """
    AI difficulty level selection scene.

    Offers three levels: easy, medium, and difficult. The choice is
    saved in game_config and redirects to the selection scene
    game mode. The behavior of the return button depends on the status
    of the player’s host.

    Attributes:
        __btn_labels (list): Translated labels for difficulty buttons.
        __btn_rects (list): Button collision rectangles.
        __btn_offsets (list): Animation offsets for each button.
    """
    def __init__(self, director):
        """
        Initializes the scene with difficulty level buttons.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__btn_labels = [self._director.trad.get_ui_word('easy'), self._director.trad.get_ui_word('medium'), self._director.trad.get_ui_word('hard')]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def handle_event(self, event):
        """
        Manages mouse interactions on the stage.

        When clicking a level button, saves the chosen level in
        game_config under the "ai" key and navigates to the "mode" scene.
        The back button redirects to "version" or "mode" depending on whether the
        player is host or not.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == self._director.trad.get_ui_word('easy'):
                        self._director.game_config["ai"] = "easy"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("mode")
                    if label == self._director.trad.get_ui_word('medium'):
                        self._director.game_config["ai"] = "medium"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("mode")
                    elif label == self._director.trad.get_ui_word('hard'):
                        self._director.game_config["ai"] = "hard"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("mode")

            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                # If the host, returns to mode selection, otherwise to version selection
                if not self._director.get_host():
                    self._director.change_scene("version")
                elif self._director.get_host():
                    self._director.change_scene("mode")
                else:
                    self._director.set_host(False)
                    self._director.change_scene("version")

    def draw(self, screen):
        """
        Draw the background, title, level buttons and back button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('setting_ai'))

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        self.draw_back_btn(screen)