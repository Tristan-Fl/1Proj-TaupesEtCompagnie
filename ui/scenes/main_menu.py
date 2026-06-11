import pygame
from ui.scenes.base_scene import BaseScene


class MainMenuScene(BaseScene):
    """
    Main menu scene of the game.

    Displays the main navigation buttons: play, themes, settings,
    credits and guide. Each button redirects to its corresponding scene.

    The back button exits the game.

    Attributes:
        __btn_texts (list): Translated labels for the menu buttons.
        __btn_rects (list): Button collision rectangles.
        __btn_offsets (list): Animation offsets for each button.
    """
    def __init__(self, director):
        """
        Initializes the main menu scene with its navigation buttons.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__btn_texts = [self._director.trad.get_ui_word("play"), self._director.trad.get_ui_word("themes"),
                            self._director.trad.get_ui_word("settings"), self._director.trad.get_ui_word("credits"), "GUIDE"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_texts)

    def activate(self, i):
        """
        Activates the menu button at the given index.

        Args:
            i (int): Index of the button in __btn_texts.
        """
        scenes = ["version", "themes", "settings", "credits", "guide"]
        if 0 <= i < len(scenes):
            self._director.change_scene(scenes[i])

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the main menu.

        Left click: activates the selected menu button or exits the game
        with the back button.
        Keyboard navigation uses nav_key() and activate().
        Escape exits the game.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(mouse_pos):
                    if i == 0:
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("version")
                    elif i == 1:
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("themes")
                    elif i == 2:
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("settings")
                    elif i == 3:
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("credits")
                    elif i == 4:
                        self._director.audio.play_sfx("click")
                        self._director.change_scene("guide")

            if self._back_rect.collidepoint(mouse_pos):
                self._director.audio.play_sfx("click")
                self._director.set_running_f()

        if self.nav_key(event, len(self.__btn_texts)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.set_running_f()

    def draw(self, screen):
        """
        Draw the main menu scene.

        Displays the animated background, the title, all menu buttons
        and the exit button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, "MENU")

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_texts, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen, self._director.trad.get_ui_word('exit'))