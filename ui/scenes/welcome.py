import pygame
from ui.scenes.base_scene import BaseScene


class WelcomeScene(BaseScene):
    """
    Home scene displayed when the application is launched.

    Displays the game title and a flashing message inviting the player
    to press a key to access the main menu.
    Any key or mouse click allows to move to the next scene.

    Attributes:
        __text_font (pygame.font): Font used for flashing message.
        __alpha (float): Opacity value of the message (0-255, cyclic).
    """
    def __init__(self, director):
        """
        Initializes the home scene.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)
        self.__text_font = pygame.font.Font(None, 32)
        self.__alpha = 0.0

    def handle_event(self, event):
        """
        Goes to the main menu on any keyboard or mouse interaction.

        Exit the application if the escape key is pressed.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            self._director.audio.play_sfx("click")
            self._director.change_scene("main")
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.set_running_f()

    def update(self):
        """
        Advance the flash animation of the invitation message.
        """
        self.__alpha = (self.__alpha + 1.5) % 255

    def draw(self, screen):
        """
        Draw the background, title and flashing message.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_cover")

        w, h = screen.get_size()

        # Title centered in the top third of the screen
        title_surf = self._ui_config.font_title.render(self._director.trad.get_ui_word('TPC'), True, self._director.ui_config.white_color_100)
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, int(h * 0.35))))

        # Flashing message at the bottom of the screen
        msg_surf = self.__text_font.render(self._director.trad.get_ui_word('press_key_to_enter'), True, self._director.ui_config.white_color_100)
        msg_surf.set_alpha(int(self.__alpha))
        screen.blit(msg_surf, msg_surf.get_rect(center=(w // 2, int(h * 0.93))))