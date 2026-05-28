import pygame
from ui.scenes.base_scene import BaseScene

class ModeMenuScene(BaseScene):
    """
    Game mode selection scene (classic or custom).

    Offers two modes: "classic" (4 fixed trays) and "custom"
    (number of trays configurable). The choice is saved in
    game_config and redirects to the corresponding scene.

    The behavior of the back button depends on the host status:
    a host returns to the network scene, a normal player to the selection
    version.

    Attributes:
        __btn_labels (list): Translated labels for fashion buttons.
        __btn_rects (list): Button collision rectangles.
        __btn_offsets (list): Animation offsets for each button.
    """
    def __init__(self, director):
        """
        Initializes the scene with mode selection buttons.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        self.__btn_labels = [self._director.trad.get_ui_word('classic'),self._director.trad.get_ui_word('custom')]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

    def go_back(self):
        """
        Go back to the previous scene depending on host status.

        A host returns to the network scene and loses its host status.
        A normal player returns to version selection.
        """
        self._director.audio.play_sfx("click")
        if not self._director.get_host():
            self._director.change_scene("version")
        else:
            self._director.set_host(False)
            self._director.change_scene("network")

    def activate(self, i):
        """
        Active the game mode at the index given via the keyboard navigation.

        Args:
            i (int): Index du bouton dans __btn_labels.
        """
        label = self.__btn_labels[i]
        if label == self._director.trad.get_ui_word('classic'):
            self._director.change_scene("players")
        elif label == self._director.trad.get_ui_word('custom'):
            self._director.change_scene("custom")

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the stage.

        When clicking on "classic": set the mode and the number of trays to 4,
        then navigates to the number of players selection.
        On clicking on "custom": set the mode and navigate to the selection
        the number of trays.
        The return and escape buttons call go_back().
        Keyboard navigation uses nav_key() and activate().

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for label, rect in zip(self.__btn_labels, self.__btn_rects):
                if rect.collidepoint(event.pos):
                    if label == self._director.trad.get_ui_word('classic'):
                        self._director.game_config["mode"] = "classic"
                        self._director.game_config["boards"] = 4
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("players")
                    elif label == self._director.trad.get_ui_word('custom'):
                        self._director.game_config["mode"] = "custom"
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("custom")
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if not self._director.get_host():
                    self._director.change_scene("version")
                else:
                    self._director.set_host(False)
                    self._director.change_scene("network")

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            if not self._director.get_host():
                self._director.change_scene("version")
            else:
                self._director.set_host(False)
                self._director.change_scene("network")

    def draw(self, screen):
        """
        Draw the background, title, mode buttons and back button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('game_mode'))

        _, self.__btn_rects = self._utils.display_btn(
            screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)