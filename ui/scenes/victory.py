import os
import pygame

from ui.scenes.base_scene import BaseScene


class VictoryScene(BaseScene):
    """
    Scene displayed at the end of the game to celebrate the winner.

    Displays the winner’s name, a victory image adapted to the theme
    current, and a button to return to the main menu.
    The victory sound is played automatically during initialization.

    Attributes:
        __background (pygame.Surface): Background image of the game board,
            or None if the file is not found.
            or None if the file is not found.
        __winner_name (str): The winning player’s name displayed on the screen.
        __winner_font (pygame.font): Font for the winner’s name.
        __button_font (pygame.font): Font of the back menu button.
        __main_menu_rect (pygame.Rect): Main menu button collision rectangle.
        __back_offset (float): Animated offset of the return button.
        __back_surf (pygame.Surface): The rendered surface of the return button text.
    """
    def __init__(self, director):
        """
       Initializes the victory scene and plays the victory sound.

       Load the game background and the victory image according to the current theme,
       retrieves the winner’s name from game_config and prepares the button
       back to the main menu.

       Args:
           director: The director managing the navigation between scenes.
       """
        super().__init__(director)

        self._ui_config.apply_theme("AGENTS")
        self._utils.reload_assets()

        cfg = self._ui_config

        # Loading the game background
        bg_file = cfg.asset_files.get("BG_win")
        bg_path = self._utils.get_path(bg_file) if bg_file else None
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None

        game_cfg = director.game_config
        self.__winner_name = game_cfg.get("winner_name", "WINNER")

        self.__winner_font = pygame.font.Font(None, 72)
        self.__button_font = cfg.font_btn

        self.__main_menu_rect = pygame.Rect(0, 0, cfg.btn_w, cfg.btn_h)
        self.__back_offset = 0
        self.__back_surf = self.__button_font.render(self._director.trad.get_ui_word("main_menu"), True, cfg.white_color_100)

        self._director.audio.play_sfx("win")

    def handle_event(self, event):
        """
        Returns to the main menu by clicking or pressing a button.

        Keys accepted: Enter, Space, Esc.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__main_menu_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

    def update(self):
        """
        No update logic for this scene.
        """
        pass

    def draw_winner_text(self, screen):
        """
        Draw the centered winner text on the victory screen.

        Displays the winner’s name followed by the translated
        “wins !” text near the top of the screen.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        cfg = self._ui_config
        w, h = screen.get_size()

        # Main text
        winner_text = f"{self.__winner_name} {self._director.trad.get_ui_word('wins')} !"

        text_surface = self.__winner_font.render(winner_text, True, cfg.white_color_100)

        text_rect = text_surface.get_rect(center=(w // 2, int(h * 0.28)))
        screen.blit(text_surface, text_rect)

    def draw(self, screen):
        """
        Draw the entire victory scene.

        Compose the background, a dark overlay, the left panel with the name
        of the winner, the victory image panel and the main menu button.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        cfg = self._ui_config
        w, h = screen.get_size()

        # Background image fullscreen
        if self.__background:
            screen.blit(pygame.transform.smoothscale(self.__background, (w, h)), (0, 0))
        else:
            screen.fill(cfg.game_bg)

        self.draw_winner_text(screen)

        # Main menu button
        self.__main_menu_rect, _, self.__back_offset = (self._utils.display_btn_back(screen, self.__back_offset, self.__back_surf))