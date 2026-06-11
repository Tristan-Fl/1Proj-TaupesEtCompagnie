import random
import os
import pygame
from ui.scenes.base_scene import BaseScene
from ui.scenes.network import NetworkScene

class OrientationScene(BaseScene):
    """
    Scene for setting up the orientation of the game boards.

    Allows the player to rotate each board in steps of 60°
    before starting the game. A "Randomize" button generates orientations
    random for all trays. The tray images are loaded
    and rotated in real time in the preview.

    Attributes:
        __font_val (pygame.font): Font to display the rotation value in degrees.
        __font_label (pygame.font): Font to display the name of each board.
        __n_boards (int): Number of boards to configure.
        __rotations (list): Current rotation of each deck (0-5, 60°S steps).
        __btn_labels (list): Labels for the "Play" and "Randomize" buttons.
        __btn_offsets (list): Button animation offsets.
        __btn_rects (list): Main button collision rectangles.
        __btn_left_rects (list): Left arrow rectangles on each board.
        __btn_right_rects (list): Right arrow rectangles on each board.
        __play_rect (pygame.Rect): "Play" button collision rectangle.
        __random_rect (pygame.Rect): "Randomize" button collision rectangle.
        __board_images (list): Uploaded images for each board.
    """
    def __init__(self, director):
        """
        Initializes the scene with default rotations and plateau images.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        cfg_ui_config = self._director.ui_config
        cfg = director.game_config

        self.__network = NetworkScene(director)

        self.__font_val = pygame.font.Font(None, 36)
        self.__font_label = pygame.font.Font(None, 30)

        self.__n_boards = cfg.get("boards")
        # All trays at 0° by default
        self.__rotations = [0] * self.__n_boards

        self.__btn_labels = [self._director.trad.get_ui_word('play'), self._director.trad.get_ui_word('randomize')]
        self.__btn_offsets = [0.0] * len(self.__btn_labels)
        self.__btn_rects = []

        self.__btn_left_rects = []
        self.__btn_right_rects = []
        self.__play_rect = pygame.Rect(cfg_ui_config.black_color_0)
        self.__random_rect = pygame.Rect(cfg_ui_config.black_color_0)

        self.__board_images = self.load_board_images()

    def load_board_images(self):
        """
        Loads the preview images for each board.

        For games with more than 4 boards, the boards beyond
        from the 4th use a random image among the first 3.

        Returns:
            list: List of loaded surfaces,
            or None if the image file is not found.
        """
        images = []

        themes_by_board = {
            1: "DEFAULT",
            2: "AGENTS",
            3: "DEFAULT",
            4: "AGENTS",
        }

        current_theme = self._ui_config.current_theme

        for i in range(1, self.__n_boards + 1):
            theme = themes_by_board.get(i, "DEFAULT")

            theme_assets = self._ui_config.get_asset_files(theme)

            if i > 4:
                board_key = f"B{random.randrange(1, 4)}"
            else:
                board_key = f"B{i}"

            path = self._utils.get_path(theme_assets[board_key])

            if os.path.isfile(path):
                images.append(pygame.image.load(path).convert_alpha())
            else:
                images.append(None)

        self._ui_config.apply_theme(current_theme)

        return images

    def activate(self, i):
        """
        Executes the button action on the given index.

        Index 0 (Play): records rotations in game_config and navigates
        to "loading" or "network" depending on the host status.
        Index 1 (Randomize): generates random rotations for all trays.

        Args:
            i (int): Index of the button enabled.
        """
        self._director.audio.play_sfx("click")
        if i == 0:
            self._director.game_config["rotations"] = self.__rotations.copy()
            if not self._director.get_host():
                self._director.change_scene("loading")
            else:
                self._director.change_scene("network")
        elif i == 1:
            # Random rotation between 0 and 5 (that is, 0° to 300°in steps of 60)
            self.__rotations = [random.randint(0, 5) for _ in range(self.__n_boards)]

    def draw_board_preview(self, screen, cx, cy, size, rotation_steps, board_index):
        """
        Draw a preview of a board with its rotation applied.

        The image is scaled proportionally in a square of
        size*2 side, then rotated according to rotation_steps * 60 degrees.

        Args:
            screen (pygame.Surface): Main rendering surface.
            cx (float): Horizontal center of the preview.
            cy (float): Vertical center of the preview.
            size (int): Half size of preview in pixels.
            rotation_steps (int): Number of rotation steps (1 step = 60°).
            board_index (int): Board index in __board_images.
        """
        img = self.__board_images[board_index]
        if img is None:
            return
        angle_deg = rotation_steps * 60
        iw, ih = img.get_size()
        ratio = iw / ih

        # Proportional scaling in the square size*2
        if ratio >= 1:
            scaled = pygame.transform.smoothscale(img, (size * 2, int(size * 2 / ratio)))
        else:
            scaled = pygame.transform.smoothscale(img, (int(size * 2 * ratio), size * 2))
        rotated = pygame.transform.rotate(scaled, -angle_deg)
        screen.blit(rotated, rotated.get_rect(center=(int(cx), int(cy))))

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the stage.

        Left click: activates the return button, the rotation arrows,
        the "Randomize" button or the "Play" button.
        Keyboard navigation: via nav_key() and activate().
        Escape: returns to the player selection.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("players")
                return

            # Left rotation arrows
            for i, rect in enumerate(self.__btn_left_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__rotations[i] = (self.__rotations[i] - 1) % 6

            # Right rotation arrows
            for i, rect in enumerate(self.__btn_right_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__rotations[i] = (self.__rotations[i] + 1) % 6
            if self.__random_rect.collidepoint(event.pos):
                self.activate(1)
            if self.__play_rect.collidepoint(event.pos):
                self.activate(0)

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("players")
            return

    def draw(self, screen):
        """
        Draw the entire orientation scene.

        Display the background, title, Play/Randomize buttons, back button,
        and for each board: its rotated preview, its name, its rotation
        in degrees and its left/right navigation arrows.

        The layout changes to a 3×2 grid for games with 5+ decks,
        and otherwise in a horizontal line.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        cfg = self._ui_config
        w, h = screen.get_size()
        mouse = pygame.mouse.get_pos()

        # Reload the images if the number of trays has changed during the session
        current_n_boards = self._director.game_config.get("boards")
        if current_n_boards != self.__n_boards:
            self.__n_boards = current_n_boards
            self.__rotations = [0] * self.__n_boards
            self.__board_images = self.load_board_images()

        self._utils.display_title(screen, self._director.trad.get_ui_word('orientation'))

        # PLAY and RANDOMIZE buttons
        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        # Get the PLAY and RANDOMIZE rects from btn_rects
        if len(self.__btn_rects) >= 2:
            self.__play_rect   = self.__btn_rects[0]
            self.__random_rect = self.__btn_rects[1]

        # Back button
        self.draw_back_btn(screen)

        # Calculation of the display area for boards
        buttons_h = len(self.__btn_labels) * (cfg.btn_h + cfg.spacing)
        boards_top = int(h * cfg.spaceTilte) + buttons_h + cfg.spacing * 2
        back_y = h - cfg.btn_h - 30
        available_h = back_y - boards_top - cfg.spacing

        # Layout in a 3×2 grid for 5+ trays, otherwise single line
        if self.__n_boards >= 5:
            cols, rows = 3, 2
            grid_w = int(w * 0.70)
            grid_x = int(w * 0.25)
            row_gap = 100
        else:
            cols, rows = self.__n_boards, 1
            grid_w = w - cfg.margin_left - 20
            grid_x = cfg.margin_left
            row_gap = 0

        cell_w = grid_w // cols
        cell_h = available_h // rows

        self.__btn_left_rects = []
        self.__btn_right_rects = []

        for i in range(self.__n_boards):
            row = i // cols
            col = i % cols

            cx = int(grid_x + col * cell_w + cell_w // 2)
            block_y_offset = -60
            cy = int(boards_top + row * cell_h + cell_h // 2 + row * row_gap + block_y_offset)

            arrow_w = 44

            # Layout and sizes adapted according to the number of lines
            if rows == 2:
                hex_size = max(min(cell_w // 2 - 26, cell_h // 2 - 22), 10)
                preview_size = int(hex_size * 1.80)

                preview_y = cy - 30
                label_y = preview_y + preview_size + 6
                value_y = label_y + 34

                left_rect = pygame.Rect(int(cx - preview_size - arrow_w + 8), int(preview_y - 18), arrow_w, 40)
                right_rect = pygame.Rect(int(cx + preview_size - 8), int(preview_y - 18), arrow_w, 40)
            else:
                hex_size = max(min(cell_w // 2 - arrow_w - 16, cell_h // 2 - 45), 10)
                preview_size = hex_size

                preview_y = cy - 20
                label_y = cy + hex_size - 10
                value_y = cy + hex_size + 14

                left_rect = pygame.Rect(int(cx - hex_size - arrow_w), int(cy - 40), arrow_w, 40)
                right_rect = pygame.Rect(int(cx + hex_size), int(cy - 40), arrow_w, 40)
            # Drawing of the board
            self.draw_board_preview(screen, cx, preview_y, preview_size, self.__rotations[i], i)

            # Board name text
            lbl = self.__font_label.render(
                f"{self._director.trad.get_ui_word('board')} {i + 1}",
                True,
                cfg.white_color_100
            )
            screen.blit(lbl, lbl.get_rect(centerx=cx, top=int(label_y)))

            # Rotation value in degrees
            val = self.__font_val.render(
                f"{self.__rotations[i] * 60}°",
                True,
                cfg.white_color_100
            )
            screen.blit(val, val.get_rect(centerx=cx, top=int(value_y)))

            self.__btn_left_rects.append(left_rect)
            self.__btn_right_rects.append(right_rect)

            # Left Hover Arrow
            if left_rect.collidepoint(mouse):
                pygame.draw.rect(screen, cfg.white_color_100, left_rect, 2, border_radius=6)
            arrow_left = self._ui_config.font_btn.render("<", True, cfg.white_color_100)
            screen.blit(arrow_left, arrow_left.get_rect(center=left_rect.center))

            # Hover Right Arrow
            if right_rect.collidepoint(mouse):
                pygame.draw.rect(screen, cfg.white_color_100, right_rect, 2, border_radius=6)
            arrow_right = self._ui_config.font_btn.render(">", True, cfg.white_color_100)
            screen.blit(arrow_right, arrow_right.get_rect(center=right_rect.center))