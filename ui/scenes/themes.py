import pygame
from ui.scenes.base_scene import BaseScene


class ThemeScene(BaseScene):
    """
    Scene for selecting the game’s visual and sound theme.

    Allows the player to choose from available themes. The app
    of the theme updates the visual configuration, reloads the assets
    and change the music accordingly.

    Attributes:
        __theme_names (list): Identifiers of available themes.
        __btn_offsets (list): Animation offsets for each button.
        __btn_rects (list): Button collision rectangles.
    """
    def __init__(self, director):
        """
        Initializes the scene with the list of available themes.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__theme_names = ["DEFAULT", "AGENTS", ]
        self.__btn_offsets = [0.0] * len(self.__theme_names)
        self.__btn_rects = []

    def go_back(self):
        """
        Play the click sound and return to the main menu.
        """
        self._director.audio.play_sfx("click")
        self._director.change_scene("main")

    def activate(self, i):
        """
        Applies the selected theme and updates all assets.

        Save the theme in game_config, apply the news
        colors and fonts via UIConfig, reload the graphic assets
        and launches the music associated with the theme.

        Args:
            i (int): Theme index to apply in __theme_names.
        """
        self._director.audio.play_sfx("click")
        name = self.__theme_names[i]
        self._director.game_config["theme"] = name
        self._ui_config.apply_theme(name)
        self._utils.reload_assets()
        self._director.audio.play_music(self._ui_config.get_theme_music(name))


    def handle_event(self, event):
        """
        Handles keyboard and mouse interactions on the Stage.

        When you click a theme button, apply the corresponding theme.
        The back and escape buttons bring you to the main menu.
        Keyboard navigation is handled via nav_key() and activate().

        Args:
            event (pygame.event): Pygame event to process.
        """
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
        """
        Draw the background, title, theme buttons and back button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('themes'))

        _, self.__btn_rects = self._utils.display_btn(screen, self.__theme_names, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        self.draw_back_btn(screen)
