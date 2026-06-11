import pygame
from ui.scenes.base_scene import BaseScene


class SettingsScene(BaseScene):
    """
        Scene of the game settings.

        Allows you to switch to full screen, to change the language (out of part),
        and to adjust the volumes of the music and sound effects via
        interactive sliders with hover animation.

        The back button redirects to the game scene if a game is in progress,
        or to the main menu otherwise.

        Attributes:
            __btn_labels (list): Translated labels for buttons (full screen, language).
            __btn_rects (list): Button collision rectangles.
            __btn_offsets (list): Animation offsets for each button.
            __music_volume (float): Current music volume (0.0 to 1.0).
            __sfx_volume (float): Current volume of sound effects (0.0 to 1.0).
            __music_slider_rect (pygame.Rect): Collision rectangle of the music slider.
            __sfx_slider_rect (pygame.Rect): SFX slider collision rectangle.
            __drag_music (bool): True if the music slider is moving.
            __drag_sfx (bool): True if the SFX slider is moving.
            __music_offset (float): Animation offset of the music block.
            __sfx_offset (float): Animation offset of the SFX block.
            __music_hovered (bool): True if the music block is hovered.
            __sfx_hovered (bool): True if the SFX block is hovered.
        """
    def __init__(self, director):
        """
        Initializes the settings scene.

        Retrieves the current volumes from the AudioManager and initializes
        the off-screen slider rectangles (updated at the first draw).

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        cfg_ui_config = self._director.ui_config

        self.__btn_labels = [self._director.trad.get_ui_word('fullscreen')]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * len(self.__btn_labels)

        # Volumes retrieved from the AudioManager to initialize the sliders
        self.__music_volume = self._director.audio.get_music_volume()
        self.__sfx_volume = self._director.audio.get_sfx_volume()

        # Rectangles initialized off screen, updated in draw()
        self.__music_slider_rect = pygame.Rect(cfg_ui_config.black_color_0)
        self.__sfx_slider_rect = pygame.Rect(cfg_ui_config.black_color_0)

        self.__drag_music = False
        self.__drag_sfx = False

        self.__music_offset = 0.0
        self.__sfx_offset = 0.0
        self.__music_hovered = False
        self.__sfx_hovered = False

    @staticmethod
    def set_slider_value(slider_rect, mouse_x):
        """
        Calculates the normalized value (0.0 to 1.0) of a slider according to mouse position X.

        Args:
            slider_rect (pygame.Rect): Slider rectangle.
            mouse_x (int): Current mouse position X.

        Returns:
            float: Slider value clamped between 0.0 and 1.0.
        """
        value = (mouse_x - slider_rect.x) / slider_rect.width
        return max(0.0, min(1.0, value))

    def go_back(self):
        """
        Go back to the previous scene depending on the game state.

        Redirects to the game scene if a game is in progress,
        to the main menu otherwise.
        """
        self._director.audio.play_sfx("click")
        if self._director.get_start():
            self._director.change_scene("game")
        else:
            self._director.change_scene("main")

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the stage.

        Left click: activates the buttons (full screen, language), starts
        the drag of the sliders or activate the return button.
        Relaxation: stop the drag.
        Mouse movement: updates the volumes if a slider is in drag.
        Keyboard navigation: toggles full screen via nav_key().
        Escape: return to the previous scene.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if i == 0:
                        self._utils.toggle_fullscreen()
                    if i == 1 and not self._director.get_start():
                        self._director.next_language()

            if self.__music_slider_rect.collidepoint(event.pos):
                self.__drag_music = True
                self.__music_volume = self.set_slider_value(self.__music_slider_rect, event.pos[0])
                self._director.audio.set_music_volume(self.__music_volume)

            if self.__sfx_slider_rect.collidepoint(event.pos):
                self.__drag_sfx = True
                self.__sfx_volume = self.set_slider_value(self.__sfx_slider_rect, event.pos[0])
                self._director.audio.set_sfx_volume(self.__sfx_volume)
                self._director.audio.play_sfx("click")

            if self._back_rect.collidepoint(event.pos):
                self.go_back()

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.__drag_music = False
            self.__drag_sfx = False

        if event.type == pygame.MOUSEMOTION:
            if self.__drag_music:
                self.__music_volume = self.set_slider_value(self.__music_slider_rect, event.pos[0])
                self._director.audio.set_music_volume(self.__music_volume)
            if self.__drag_sfx:
                self.__sfx_volume = self.set_slider_value(self.__sfx_slider_rect, event.pos[0])
                self._director.audio.set_sfx_volume(self.__sfx_volume)

        if self.nav_key(event, len(self.__btn_labels)):
            self._utils.toggle_fullscreen()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.go_back()

    def draw(self, screen):
        """
        Draw the entire scene settings.

        Adapts the buttons displayed according to whether the game is in progress or not
        (The language button is only available outside the game). Sets and
        draw the volume sliders with their hover animation.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        # The available buttons vary according to the state of the game
        if not self._director.get_start():
            self.__btn_labels = [self._director.trad.get_ui_word('fullscreen'), self._director.trad.get_next_language_name()]
            self.__btn_offsets = [0.0] * len(self.__btn_labels)
        else :
            self.__btn_labels = [self._director.trad.get_ui_word('fullscreen')]
            self.__btn_offsets = [0.0] * len(self.__btn_labels)
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('settings'))

        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)
        cfg = self._ui_config
        w, h = screen.get_size()

        base_x = cfg.margin_left
        slider_w = 320
        slider_h = 8
        knob_r = 12

        label_h = cfg.font_btn.size("A")[1]
        track_offset = label_h + 8
        block_h = track_offset + slider_h // 2 + knob_r

        # Vertical position of the sliders: under the buttons outside the game, or at a fixed position if a game is in progress
        if not self._director.get_start():
            last_btn = self.__btn_rects[1]
            music_y = last_btn.bottom + 40
            sfx_y = music_y + self._ui_config.btn_h + self._ui_config.spacing

            mx = base_x + self.__music_offset
            sx = base_x + self.__sfx_offset

            self.__music_slider_rect = pygame.Rect(mx + 20, music_y + track_offset, slider_w, slider_h)
            self.__sfx_slider_rect = pygame.Rect(sx + 20, sfx_y + track_offset, slider_w, slider_h)
        else :
            start_y = int(h * cfg.spaceTilte)
            step = cfg.btn_h + cfg.spacing

            music_y = start_y + step
            sfx_y = music_y + step

            mx = base_x + self.__music_offset
            sx = base_x + self.__sfx_offset
            self.__music_slider_rect = pygame.Rect(mx + 20, music_y + track_offset, slider_w, slider_h)
            self.__sfx_slider_rect = pygame.Rect(sx + 20, sfx_y + track_offset, slider_w, slider_h)

        mouse_pos = pygame.mouse.get_pos()
        anim = cfg.anim_speed
        target = cfg.target_offset

        music_hover_rect = pygame.Rect(base_x + 10, music_y - 5, slider_w + 20, block_h + 10)
        sfx_hover_rect = pygame.Rect(base_x + 10, sfx_y - 5, slider_w + 20, block_h + 10)

        music_hovered = music_hover_rect.collidepoint(mouse_pos)
        sfx_hovered = sfx_hover_rect.collidepoint(mouse_pos)

        if music_hovered and not self.__music_hovered:
            self._director.audio.play_sfx("hover")
        if sfx_hovered and not self.__sfx_hovered:
            self._director.audio.play_sfx("hover")

        self.__music_hovered = music_hovered
        self.__sfx_hovered = sfx_hovered

        if music_hovered:
            self.__music_offset += (target - self.__music_offset) * anim
        else:
            self.__music_offset += (0 - self.__music_offset) * anim

        if sfx_hovered:
            self.__sfx_offset += (target - self.__sfx_offset) * anim
        else:
            self.__sfx_offset += (0 - self.__sfx_offset) * anim

        mx = base_x + self.__music_offset
        sx = base_x + self.__sfx_offset

        slider_colors = (cfg.game_waiting, cfg.white_color_100, cfg.white_color_100)

        self.__music_slider_rect = pygame.Rect(mx + 20, music_y + track_offset, slider_w, slider_h)
        self.draw_slider(screen, cfg, self._director.trad.get_ui_word('music'), self.__music_volume, self.__music_slider_rect, music_hovered, mx, slider_colors)

        self.__sfx_slider_rect = pygame.Rect(sx + 20, sfx_y + track_offset, slider_w, slider_h)
        self.draw_slider(screen, cfg, "SFX", self.__sfx_volume, self.__sfx_slider_rect, sfx_hovered, sx, slider_colors)

        self.draw_back_btn(screen)

    def draw_slider(self, screen, cfg, label, volume, slider_rect, hovered, offset_x, colors):
        """
        Draw a volume slider with its label, track and cursor.

        Displays the label with the current percentage, a background track,
        a filling track proportional to the volume, and a slider
        Circular. A contour is drawn around the block when it is hovered over.

        Args:
            screen (pygame.Surface): Main rendering surface.
            cfg: UI configuration containing colors, fonts and dimensions.
            label (str): Name of the displayed slider ("Music", "SFX", etc.).
            volume (float): Tidal volume between 0.0 and 1.0.
            slider_rect (pygame.Rect): Rectangle of the slider track.
            hovered (bool): True if the slider block is hovered over.
            offset_x (float): Animated horizontal offset of the block.
            colors (tuple): Color tuple (background track, fill, slider).
        """
        cfg.game_waiting, cfg.white_color_100, cfg.white_color_100 = colors
        knob_r = cfg.slider_knob_radius
        slider_h = slider_rect.height
        slider_w = slider_rect.width

        y = slider_rect.y
        x = slider_rect.x

        label_h = cfg.font_btn.size("A")[1]
        track_offset = label_h + 24
        label_y = (y - track_offset) + (cfg.btn_h - label_h) // 2

        # Label with current percentage
        text = cfg.font_btn.render(f"{label} : {int(volume * 100)}%", True, cfg.btn_texts_color)
        screen.blit(text, (x, label_y))

        if hovered:
            pygame.draw.rect(screen, self._director.ui_config.white_color_100, pygame.Rect(offset_x + 10, y - 50, slider_w + 20, slider_h + 70), 2, border_radius=10)

        # Background track, proportional padding, and circular slider
        pygame.draw.rect(screen, cfg.game_waiting, slider_rect, border_radius=8)
        fill_w = int(slider_w * volume)
        pygame.draw.rect(screen, cfg.white_color_100, (x, y, fill_w, slider_h), border_radius=8)
        pygame.draw.circle(screen, cfg.white_color_100, (x + fill_w, slider_rect.centery), knob_r)