import pygame
from ui.scenes.base_scene import BaseScene


class PlayersScene(BaseScene):
    """
    Scene for selecting the number of players.

    Offers three options (2, 3, or 4 players). The choice is saved
    in game_config and redirects to the orientation selection scene.
    The back button redirects to the custom stage or fashion scene.
    according to the selected game mode.

    Attributes:
        __player_choices (list): Number of players available.
        __btn_labels (list): Translated labels for buttons.
        __btn_rects (list): Button collision rectangles.
        __btn_offsets (list): Animation offsets for each button.
    """
    def __init__(self, director):
        """
        Initializes the scene with the number of players selection buttons.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__player_choices = [2, 3, 4]
        self.__btn_labels = [f"{n} {self._director.trad.get_ui_word('players')}" for n in self.__player_choices]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def go_back(self):
        """
        Go back to the previous scene depending on the game mode selected.

        Redirects to "mode" in classic mode, to "custom" otherwise.
        """
        self._director.audio.play_sfx("click")
        if self._director.game_config.get("mode") == "classic":
            self._director.change_scene("mode")
        else:
            self._director.change_scene("custom")

    def activate(self, i):
        """
        Saves the chosen number of players and navigates to the orientation selection.

        Args:
            i (int): Choice index in __player_choices.
        """
        self._director.audio.play_sfx("click")

        self._director.game_config["players"] = i + 2

        if self._director.game_config.get("boards") is None:
            self._director.game_config["boards"] = 4

        self._director.change_scene("orientation")

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the stage.

        When clicking a button, records the number of players in game_config
        and navigates to the orientation scene. The back and escape buttons
        Call go_back(). Keyboard navigation uses nav_key() and activate().

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, (label, rect) in enumerate(zip(self.__btn_labels, self.__btn_rects)):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self._director.game_config["players"] = self.__player_choices[i]
                    self._director.change_scene("orientation")
            if self._back_rect.collidepoint(event.pos):
                self.go_back()

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go_back()

    def draw(self, screen):
        """
        Draw the background, title, selection buttons and back button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word("players"))

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)