import pygame
from ui.scenes.base_scene import BaseScene


class CustomBoardsScene(BaseScene):
    """
    Custom board selection scene.

    Allows the player to choose the number of boards
    used in custom game mode.

    The selected number of boards is saved in game_config
    before redirecting to the player selection scene.

    Attributes:
        __board_choices (list): Available board count choices.
        __btn_labels (list): Translated labels for board buttons.
        __btn_rects (list): Button collision rectangles.
        __btn_offsets (list): Animation offsets for each button.
    """
    def __init__(self, director):
        """
        Initializes the custom boards selection scene.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__board_choices = [3, 4, 5, 6]
        self.__btn_labels = [f"{n} {self._director.trad.get_ui_word('boards')}" for n in self.__board_choices]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def go_back(self):
        """
        Returns to the game mode selection scene.
        """
        self._director.audio.play_sfx("click")
        self._director.change_scene("mode")

    def activate(self, i):
        """
        Active the board choice at the given index
        via keyboard navigation.

        Args:
            i (int): Index of the selected button.
        """
        n = self.__board_choices[i]
        self._director.game_config["mode"] = "custom"
        self._director.game_config["boards"] = n
        self._director.audio.play_sfx("click")
        self._director.change_scene("players")

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the scene.

        Left click: selects the number of boards or returns
        to the previous scene with the back button.
        Keyboard navigation uses nav_key() and activate().
        Escape returns to the game mode selection scene.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(event.pos):
                    n = self.__board_choices[i]
                    self._director.game_config["mode"] = "custom"
                    self._director.game_config["boards"] = n
                    self._director.audio.play_sfx("click")
                    self._director.change_scene("players")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("mode")

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("mode")

    def draw(self, screen):
        """
        Draw the custom boards selection scene.

        Displays the animated background, the title,
        the board selection buttons and the back button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('number_of_boards'))

        _ , self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)