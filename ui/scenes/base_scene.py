import pygame


class BaseScene:
    """
    Base class for all scenes.

    Provides common behaviors for each scene: keyboard navigation,
    display of the return button and interface to implement for the loop
    main (handle_event, update, draw).

    All scenes inherit this class and overload the methods
    handle_event(), update() and draw() as needed.


    Attributes:
        _director: The stage manager, access point to global services
            (audio, translations, UI configuration, utilities).
        _ui_config: Interface configuration (colors, fonts, dimensions).
        _utils: Display utilities shared between scenes.
        _back_offset (float): Animated offset of the return button.
        _back_rect (pygame.Rect): Collision rectangle of the return button.
        _selected_index (int): Index of the currently selected item
                               keyboard (-1 if none).
    """
    def __init__(self, director):
        """
        Initializes the base scene with the scene director.

        Args:
            director: The director managing navigation between scenes and
                access to global services (audio, trad, ui_config, utils).
        """
        self._director  = director
        self._ui_config = director.ui_config
        self._utils = director.utils

        # Bouton BACK/EXIT
        self._back_offset = 0.0
        self._back_rect   = pygame.Rect(self._ui_config.black_color_0)

        # -1 means that no item is selected
        self._selected_index = -1

    def nav_key(self, event, count: int) -> bool:
        """
        Handles keyboard navigation in a list of items.

        Resets the selection if the mouse moves (click priority).
        The UP/DOWN keys move the selection in a circular fashion.
        and trigger a hover sound. The RETURN key confirms the
        selecting and triggers a click sound.

        Args:
            event (pygame.event): Pygame event to process.
            count (int): Total number of navigable items.

        Returns:
            bool: True if RETURN was pressed with a selected element,
            False in all other cases.
        """
        if event.type == pygame.MOUSEMOTION:
            # Mouse movement disables keyboard selection
            self._selected_index = -1

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self._selected_index = (self._selected_index - 1) % count
                self._director.audio.play_sfx("hover")
            elif event.key == pygame.K_DOWN:
                self._selected_index = (self._selected_index + 1) % count
                self._director.audio.play_sfx("hover")
            elif event.key == pygame.K_RETURN and self._selected_index >= 0:
                self._director.audio.play_sfx("click")
                return True

        return False

    def draw_back_btn(self, screen, label=None):
        """
        Displays the back button on the screen.

        Use the translated word "back" by default if no label is provided.
        Updates the collision rectangle and animation offset of the button.

        Args:
            screen (pygame.Surface): Surface on which to draw the button.
            label (str): Text of the button. Use the "back" translation if None.
        """
        if label is None:
            label = self._director.trad.get_ui_word('back')
        surf = self._ui_config.font_btn.render(label, True, self._director.ui_config.white_color_100)
        self._back_rect, _, self._back_offset = self._utils.display_btn_back(screen, self._back_offset, surf)

    def handle_event(self, event):
        """
        Processes a Pygame event. To overload in the girl scenes.

        Args:
            event (pygame.event): Event to be processed.
        """
        pass

    def update(self):
        """
        Updates the scene logic. To be overridden in girl scenes.
        """
        pass

    def draw(self, screen):
        """
        Draw the scene on the screen. Overload it in girl scenes.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        pass