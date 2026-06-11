import math
import os
import pygame
from ui.scenes.base_scene import BaseScene
from ui.hex_render import HexRenderer
from gameLogic.game_manager import GameManager
from random import randint


class GameScene(BaseScene):
    """
    Main game scene.

    Handles the hexagonal board rendering, player interactions,
    game phases, local and network gameplay,
    and all in-game user interface elements.

    Inherits from BaseScene to access the director,
    UI configuration and utility functions.

    Attributes:
        __background (pygame.Surface): Main game background.
        __bg_player (pygame.Surface): Player card background.
        __bg_widgets (pygame.Surface): Widget background.
        __icon_quit (pygame.Surface): Quit button icon.
        __icon_settings (pygame.Surface): Settings button icon.

        __gameManager (GameManager): Main game logic manager.
        __hex (HexRenderer): Hexagonal grid renderer.

        __all_tiles (list): Flat list of all board tiles.

        __current_board (int): Current displayed board.
        __hex_size (int): Current hexagon size.
        __offset_x (float): Horizontal grid offset.
        __offset_y (float): Vertical grid offset.

        __disk_rects (list): Clickable disk rectangles.
        __pass_turn_rect (pygame.Rect): Pass turn button rectangle.

        __show_quit_confirm (bool): Quit confirmation popup state.

        __network (bool): Network game state.
        __client: Multiplayer client instance.
    """
    def __init__(self, director):
        """
        Initializes the game scene and all rendering assets.

        Loads the game backgrounds, icons, board assets,
        game configuration and game manager.

        Also initializes the hexagonal renderer,
        user interface state and network variables.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        # Background image under the board
        bg_path = self._utils.get_path(self._ui_config.asset_files['BG_game'])
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None

        # Player background image
        bg_player_path = self._utils.get_path(self._ui_config.asset_files['BG_player'])
        self.__bg_player = pygame.image.load(bg_player_path).convert_alpha() if os.path.isfile(bg_player_path) else None

        # Writing background image
        bg_widgets_path = self._utils.get_path(self._ui_config.asset_files['BG_widgets'])
        self.__bg_widgets = pygame.image.load(bg_widgets_path).convert_alpha() if os.path.isfile(bg_widgets_path) else None

        # Icons QUIT
        icon_quit_path = self._utils.get_path(self._ui_config.asset_files['quit'])
        self.__icon_quit = pygame.image.load(icon_quit_path).convert_alpha() if os.path.isfile(icon_quit_path) else None

        # Icone SETTINGS
        icon_settings_path = self._utils.get_path(self._ui_config.asset_files['set'])
        self.__icon_settings = pygame.image.load(icon_settings_path).convert_alpha() if os.path.isfile(icon_settings_path) else None

        # Configuration of the part (transmitted by the director)
        cfg = director.game_config
        self.__n_players = cfg.get("players")
        self.__game_mode = cfg.get("mode")
        self.__n_boards = cfg.get("boards") or 2
        self.__rotations = cfg.get("rotations", [0, 0, 0, 0])
        self.__version = cfg.get("version")
        self.__level_ai = cfg.get("ai")
        self.__ai_timer = 0
        self.__ai_delay = 30

        self.__network = self._director.game_config.get("network", False)
        self.__client = self._director.game_config.get("client")
        self.__extra_board_keys = {}

        self.__player_names = cfg.get("player_list", [f"{self._director.trad.get_ui_word('player')} {i + 1}" for i in range(self.__n_players)])

        # Clickable area of the QUIT and SETTINGS button
        self.__quit_rect = pygame.Rect(6, (self._ui_config.header_h - 36) // 2, 36, 36)
        self.__set_rect = pygame.Rect(6 + 36 + 8, (self._ui_config.header_h - 36) // 2 , 36, 36)

        # Game logic
        self.__gameManager = GameManager(self.__game_mode, self.__n_players, self.__n_boards, self.__version, self.__level_ai)
        self.__all_tiles = self.__gameManager.get_all_tiles_flat() # Liste plate de toutes les tuiles

        # Hexagonal rendering
        self.__hex = HexRenderer(self._director)
        self.__hex_size = 35 # Radius of an hexagone in pixels (recalculé au layout)
        self.__offset_x = 0 # Grid X center offset
        self.__offset_y = 0 # Grid Y center offset
        self.__current_board = 0 # Index of the currently displayed board
        self.__last_grid_rect = None # Cache: avoids recalculating the layout if the zone has not changed
        self.__bg_hex_image = None # Background image of the board (dynamically loaded and rotated)
        self.__bg_hex_pos = (0, 0)

        # Graphical assets
        self.__IMAGES_ORIG = {}
        self.__IMAGES = {}
        self.load_assets(35)

        # UI State
        self.__disk_rects = [] # List of (Rect, index) for click detection on the disks
        self.__pass_turn_rect = pygame.Rect(0, 0, 0, 0) # PASS TURN button (positioned at draw)
        self.__show_quit_confirm = False # Whether to display the exit confirmation popup
        self.__confirm_yes_rect = pygame.Rect(0, 0, 0, 0)
        self.__confirm_no_rect = pygame.Rect(0, 0, 0, 0)

        # "Your turn" alternative
        self.__blink_timer = 0
        self.__blink_visible = True

        self.__lbl = pygame.font.Font(None, 20).render(self._director.trad.get_ui_word('board'), True, self._ui_config.game_progress_on)

    def load_assets(self, size):
        """
        Loads and scales all game assets.

        Assets are resized according to the current
        hexagon size to keep a consistent appearance
        when the board layout changes.

        Args:
            size (int): Current hexagon size.
        """
        for key, filename in self._ui_config.asset_files.items():
            path = self._utils.get_path(filename)
            if not os.path.isfile(path):
                continue
            try:
                img = pygame.image.load(path).convert_alpha()
                # Stores the high-resolution original
                if key not in self.__IMAGES_ORIG:
                    self.__IMAGES_ORIG[key] = img

                d_in = math.sqrt(3) * size
                factor = 0.98 if key.startswith('H') else 1.20
                side = int(d_in / math.sqrt(2) * factor)
                self.__IMAGES[key] = self._utils.scale_contain(img, side, side)
            except pygame.error:
                pass

    def process_phase(self, mouse_pos):
        """
        Executes the action corresponding to the current game phase.

        Handles pawn placement, disk selection,
        pawn selection and pawn movement.

        Supports both local and network gameplay.

        Args:
            mouse_pos (tuple): Mouse position on the screen.
        """
        gm = self.__gameManager

        if gm.get_current_player().get_is_ai() and self.__version == "ai":
            gm.play_ai_turn()
            return

        # Network
        if self.__network and self.__client:

            if self.__client.get_player_index() != gm.get_current_player().get_id():
                return

            tile = self.get_click_tile(mouse_pos)

            if gm.get_phase() == "PLACEMENT":
                if tile:
                    self.__client.send_action("place", {
                        "q": tile.get_qrs()[0],
                        "r": tile.get_qrs()[1],
                        "s": tile.get_qrs()[2]
                    })

            elif gm.get_phase() == "WAIT_DISK":
                disk = self.handle_disk_click(mouse_pos)
                if disk and disk.is_hidden():
                    disks = gm.get_current_player().get_disk_list()
                    index = next((i for i, d in enumerate(disks) if d == disk), None)
                    if index is not None:
                        self.__client.send_action("disk", {"index": index})

            elif gm.get_phase() == "SELECT_PAWN":
                if tile and tile.is_occupied():
                    self.__client.send_action("select_pawn", {
                        "q": tile.get_qrs()[0],
                        "r": tile.get_qrs()[1],
                        "s": tile.get_qrs()[2]
                    })

            elif gm.get_phase() == "MOVE":
                if tile and tile.is_occupied():
                    pawn = tile.get_pawn()

                    if pawn.get_player() == gm.get_current_player().get_id():
                        self.__client.send_action("select_pawn", {
                            "q": tile.get_qrs()[0],
                            "r": tile.get_qrs()[1],
                            "s": tile.get_qrs()[2]
                        })
                    return
                if tile:
                    self.__client.send_action("move", {
                        "q": tile.get_qrs()[0],
                        "r": tile.get_qrs()[1],
                        "s": tile.get_qrs()[2]
                    })

        # Local
        else:
            tile = self.get_click_tile(mouse_pos)

            if gm.get_phase() == "PLACEMENT":
                if tile:
                    if not gm.place_pawn(tile):
                        gm.set_selected_tile(tile)
                    else:
                        gm.set_selected_tile(None)
                        self._director.audio.play_sfx("place")

            elif gm.get_phase() == "WAIT_DISK":
                disk = self.handle_disk_click(mouse_pos)

                if disk and disk.is_hidden():
                    disks = gm.get_current_player().get_disk_list()
                    index = next((i for i, d in enumerate(disks) if d == disk), None)
                    gm.pick_disk(index)

            elif gm.get_phase() == "SELECT_PAWN":
                if tile and tile.is_occupied():
                    selected = gm.select_pawn(tile.get_pawn())
                    self._director.audio.play_sfx("click")
                    gm.set_selected_tile(tile if selected else None)

            elif gm.get_phase() == "MOVE":
                if tile and tile.is_occupied():
                    pawn = tile.get_pawn()

                    if pawn.get_player() == gm.get_current_player().get_id():
                        gm.reset_to_select()
                        gm.set_selected_tile(None)

                        if gm.select_pawn(pawn):
                            gm.set_selected_tile(tile)
                        return

                if tile:
                    if gm.move_pawn(tile):
                        if tile.get_special():
                            self._director.audio.play_sfx("disk")
                            self._director.audio.play_sfx("special")
                        elif tile.get_hole():
                            self._director.audio.play_sfx("hole")
                        else:
                            self._director.audio.play_sfx("move")

                        if not gm.check_special_case(tile):
                            gm.set_selected_tile(None)
                            gm.end_turn()

    def on_resume(self):
        """
        Restores the current network game state
        when returning to the game scene.
        """
        if self.__network and self.__client:
            self.__last_grid_rect = None
            state = self.__client.get_last_known_state()
            if state:
                self.apply_game_state(state)

    def handle_disk_click(self, mouse_pos):
        """
        Returns the disk clicked in the right panel.

        Args:
            mouse_pos (tuple): Mouse position.

        Returns:
            Disk : Clicked disk or None.
        """
        disks = self.__gameManager.get_current_player().get_disk_list()
        for rect, i in self.__disk_rects:
            if rect.collidepoint(mouse_pos):
                self._director.audio.play_sfx("disk")
                return disks[i]
        return None

    def get_click_tile(self, mouse_pos):

        """
        Returns the tile closest to the click, if it is within a hexagon radius.
        Euclidean distance algorithm squared to each tile center.

        Args:
            mouse_pos (tuple): Mouse position.

        Returns:
            Tile : Selected tile or None.
        """

        best, closest = 10 ** 18, None
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            cx, cy = self.px(q, r)
            d = self._utils.dist2(mouse_pos, (cx, cy))
            if d < best:
                best, closest = d, tile
        if closest and best < self.__hex_size ** 2:
            return closest
        return None

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions during the game.

        Allows interacting with the board, opening settings,
        passing a turn and displaying the quit confirmation popup.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # If the confirmation popup is open, we intercept all clicks
            if self.__show_quit_confirm:
                if self.__confirm_yes_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if self.__network and self.__client:
                        self.__client.disconnect()
                    self._director.set_start(False)
                    if self._director.get_host():
                        self._director.change_scene("network")
                    else:
                        self._director.change_scene("main")
                elif self.__confirm_no_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__show_quit_confirm = False
                return

            if self.__quit_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self.__show_quit_confirm = True
                return

            if self.__set_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("settings")
                return
            if self.__pass_turn_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if self.__network and self.__client:
                    self.__client.send_action("pass_turn")
                else:
                    self.__gameManager.pass_turn()
                return

            self.process_phase(event.pos)

        # Escape toggle the quit popup
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.__show_quit_confirm = not self.__show_quit_confirm

    def update(self):
        """
        Updates the game state.

        Handles AI turns, network synchronization,
        board transitions and game progression.
        """
        if self.__version == "ai" and self.__gameManager.get_current_player().get_is_ai():
            self.__ai_timer += 1

            if self.__ai_timer >= self.__ai_delay:
                self.__ai_timer = 0
                self.process_phase(None)

        # Your turn effect
        self.__blink_timer += 1
        if self.__blink_timer >= 30:  # 30 frames (0.5s at 60fps)
            self.__blink_timer = 0
            self.__blink_visible = not self.__blink_visible

        gm = self.__gameManager

        if self.__network and self.__client:
            if not self.__client.is_connected() or self.__client.is_kicked():
                error = self.__client.get_error() or "a player left the game"
                self._director.game_config["network_error"] = error
                self._director.set_start(False)
                self._director.change_scene("network")
                return

            state = self.__client.get_game_state()
            if state:
                self.apply_game_state(state)
                self.__client.set_game_state(None)

        if not self.__network:
            if gm.get_phase() == "PLACEMENT":
                for player in gm.get_players():
                    for disk in player.get_disk_list():
                        disk.reveal()

        if gm.get_phase() == "GRID_OVER":
            if gm.change_grid():
                self.__all_tiles = gm.get_all_tiles_flat()

                if gm.get_current_level() == 2:
                    self._ui_config.apply_theme("AGENTS")
                    self._director.game_config["theme"] = "AGENTS"

                self.reload_theme_assets()

                if gm.get_phase() != "GAME_OVER":
                    gm.set_phase("WAIT_DISK")

    def reload_theme_assets(self):
        bg_path = self._utils.get_path(self._ui_config.asset_files['BG_game'])
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None

        bg_player_path = self._utils.get_path(self._ui_config.asset_files['BG_player'])
        self.__bg_player = pygame.image.load(bg_player_path).convert_alpha() if os.path.isfile(bg_player_path) else None

        bg_widgets_path = self._utils.get_path(self._ui_config.asset_files['BG_widgets'])
        self.__bg_widgets = pygame.image.load(bg_widgets_path).convert_alpha() if os.path.isfile(
            bg_widgets_path) else None

        self.__IMAGES_ORIG.clear()
        self.__IMAGES.clear()
        self.load_assets(self.__hex_size)

        self.__bg_hex_image = None
        self.__last_grid_rect = None

        self.__bg_cache = {}


    def apply_game_state(self, state):
        """
        Applies a synchronized network game state.

        Updates players, disks, tiles, pawns
        and the current game phase.

        Args:
            state (dict): Network game state received from the server.
        """
        gm = self.__gameManager

        self.__all_tiles = gm.get_all_tiles_flat()
        self.__last_grid_rect = None

        gm.set_phase(state["phase"])
        gm.set_current_player_index(state["current_player"])
        gm.set_disk_value(state.get("disk_value"))

        server_level = state.get("level")
        max_level = self.__gameManager.get_n_boards() + 1

        if server_level and server_level != gm.get_current_level() and server_level < max_level:
            gm.reload_grid_for_level(server_level)
            self.__all_tiles = gm.get_all_tiles_flat()
            self.__last_grid_rect = None

        for tile_data in state["tiles"]:
            tile = gm.find_tile_by_coords(tile_data["q"], tile_data["r"], tile_data["s"])
            if tile is None:
                continue

            tile.remove_pawn()

            if tile_data["hole"]:
                tile.set_hole()
            else:
                tile.remove_hole()

            if tile_data["special"]:
                tile.set_special()
            else:
                tile.remove_special()

            if tile_data["pawn"] is not None:
                from gameLogic.pawn import Pawn
                pawn = Pawn(tile_data["pawn"], tile)
                tile.set_pawn(pawn)
                player = gm.get_players()[tile_data["pawn"]]
                if pawn not in player.get_pawn_list():
                    player.set_pawn(pawn)


        players_disks = state.get("players_disks", [])

        for i, player in enumerate(gm.get_players()):
            if i >= len(players_disks):
                continue

            disk_list = player.get_disk_list()
            server_disks = players_disks[i]

            if not disk_list:
                from gameLogic.disk import Disk
                for disk_data in server_disks:
                    disk = Disk(disk_data["value"])
                    if not disk_data["hidden"]:
                        disk.reveal()
                    player.set_disk(disk)
            else:
                from gameLogic.disk import Disk
                player.clear_disks()

                for disk_data in server_disks:
                    disk = Disk(disk_data["value"])
                    if disk_data["hidden"]:
                        disk.hide()
                    else:
                        disk.reveal()
                    player.set_disk(disk)

        selected = state.get("selected_pawn")
        if selected:
            tile = gm.find_tile_by_coords(selected["q"], selected["r"], selected["s"])
            if tile and tile.is_occupied():
                gm.set_selected_pawn(tile.get_pawn())
                gm.set_selected_tile(tile)
        else:
            gm.set_selected_pawn(None)
            gm.set_selected_tile(None)

        players_eliminated = state.get("players_eliminated", [])

        for i, player in enumerate(gm.get_players()):
            if i < len(players_eliminated) and players_eliminated[i]:
                player.eliminate()

            player.clear_pawns()

        for tile in self.__all_tiles:
            if tile.is_occupied():
                pawn = tile.get_pawn()
                player = gm.get_players()[pawn.get_player()]
                if pawn not in player.get_pawn_list():
                    player.set_pawn(pawn)

        winner_id = state.get("winner")

        if winner_id is not None:
            self._director.game_config["winner_name"] = self.__player_names[winner_id]

    def px(self, q, r):
        """
        Converts axial coordinates into screen coordinates.

        Args:
            q (int): Axial q coordinate.
            r (int): Axial r coordinate.

        Returns:
            tuple: Screen position in pixels.
        """
        return self.__hex.hex_to_pixel(q, r, self.__hex_size, self.__offset_x, self.__offset_y, self.__rotations, self.__current_board)

    def compute_grid_layout(self, grid_rect):
        """
        Computes the board layout and rendering parameters.

        Calculates the hexagon size, grid offsets,
        board background placement and asset scaling.

        Args:
            grid_rect (pygame.Rect): Available board area.
        """
        # Calculation of rendering parameters (hex_size, offset) via HexRenderer
        self.__hex_size, self.__offset_x, self.__offset_y = self.__hex.compute_layout(self.__all_tiles, grid_rect)

        # Calculation of the pixel bounding box for all the tiles
        positions = [self.px(*t.get_qrs()[:2]) for t in self.__all_tiles]
        hw = (math.sqrt(3) / 2) * self.__hex_size  # Half width of a hexagon
        hh = self.__hex_size  # Half-height of a hexagon
        xs = [p[0] for p in positions]
        ys = [p[1] for p in positions]
        left, right = min(xs) - hw, max(xs) + hw
        top, bot = min(ys) - hh, max(ys) + hh
        gw, gh = int(right - left), int(bot - top)

        # Loading, rotating, and scaling the background image
        self.__bg_hex_pos = (int(left), int(top))
        level = self.__gameManager.get_current_level()
        if level > 4:
            if level not in self.__extra_board_keys:
                self.__extra_board_keys[level] = f"B{randint(1, 4)}"
            board_key = self.__extra_board_keys[level]
        else:
            board_key = f"B{level}"

        bg_path = self._utils.get_path(self._ui_config.asset_files.get(board_key, ''))
        if os.path.isfile(bg_path):
            orig = pygame.image.load(bg_path).convert_alpha()
            scale = 1.15  # Grid Margin
            angle_deg = self.__rotations[self.__current_board] * 60

            # The rotation expands the content with rot_scale compensates to avoid crop.
            rot_scale = abs(math.cos(math.radians(angle_deg))) + abs(math.sin(math.radians(angle_deg)))

            if angle_deg != 0:
                # Other angles 60° 120°180° 240°300°
                bw, bh = int(gw * scale * rot_scale - 25), int(gh * scale * rot_scale + 25)
                orig = pygame.transform.rotate(orig, -angle_deg)
            else:
                # Angle 0 scaling rotation step
                bw, bh = int(gw * scale - 15), int(gh * scale + 15)

            self.__bg_hex_image = pygame.transform.smoothscale(orig, (bw, bh))
            # Refocus, the enlarged image remains centered on the grid
            self.__bg_hex_pos = (int(left - (bw - gw) / 2), int(top - (bh - gh) / 2))
        else:
            self.__bg_hex_image = None

        # Recharge the assets to the new size of the hexagon
        self.load_assets(self.__hex_size)
        self.__last_grid_rect = grid_rect.copy()

    def draw(self, screen):
        """
        Draw the entire game scene.

        Displays the board, game interface,
        player panels, game information,
        confirmation popups and victory transitions.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        w, h = screen.get_size()
        cfg = self._ui_config

        HEADER_H = cfg.header_h
        FOOTER_H = cfg.footer_h
        LEFT_W = cfg.left_w
        RIGHT_W = cfg.right_w

        grid_rect = pygame.Rect(LEFT_W, HEADER_H, w - LEFT_W - RIGHT_W, h - HEADER_H - FOOTER_H)
        left_rect = pygame.Rect(0, HEADER_H, LEFT_W, h - HEADER_H - FOOTER_H)
        right_rect = pygame.Rect(w - RIGHT_W, HEADER_H, RIGHT_W, h - HEADER_H - FOOTER_H)
        header_rect = pygame.Rect(0, 0, w, HEADER_H)
        footer_rect = pygame.Rect(0, h - FOOTER_H, w, FOOTER_H)

        mouse = pygame.mouse.get_pos()

        # Global background image
        if self.__background:
            screen.blit(pygame.transform.smoothscale(self.__background, (w, h)), (0, 0))
        else:
            screen.fill((20, 20, 35))

        # Recalculation of the layout only if the grid area has changed (resize or first frame)
        if self.__last_grid_rect != grid_rect:
            self.compute_grid_layout(grid_rect)

        # Header
        self.draw_header(screen, header_rect, mouse)

        # Progress bar
        self.draw_left_panel(screen, left_rect)

        # Grid area
        screen.set_clip(grid_rect)

        grid_surf = pygame.Surface((grid_rect.width, grid_rect.height), pygame.SRCALPHA)
        screen.blit(grid_surf, grid_rect.topleft)

        screen.set_clip(grid_rect)

        if self.__bg_hex_image:
            screen.blit(self.__bg_hex_image, self.__bg_hex_pos)

        self.draw_hex_edges(screen)

        # Rendering of hexagons opacity 0 = invisible except border for diff with hover
        cfg = self._ui_config
        phase = self.game_scene__phase()
        current_player_id = self.__gameManager.get_current_player().get_id()
        pawn_color = cfg.player_colors[current_player_id]
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            is_selectable = (phase == "SELECT_PAWN" and tile.is_occupied() and tile.get_pawn().get_player() == current_player_id)
            self.__hex.draw_hexagon(surface=screen, color=cfg.get_tile_color(tile), center=self.px(q, r), hex_size=self.__hex_size, opacity=0, border_color=pawn_color if is_selectable else None, border_width=2 if is_selectable else 0)

        # Highlighting of the selected tile (current player color)
        sel = self.__gameManager.get_selected_tile()
        if sel:
            q, r, _ = sel.get_qrs()
            color = cfg.player_colors[self.__gameManager.get_current_player().get_id()]
            self.__hex.draw_hexagon(screen, color, self.px(q, r), self.__hex_size, opacity=180, border_color=color, border_width=3)

        # Highlighting of the tile hover (different depending on whether restricted area selected)
        hovered = self.get_click_tile(mouse)
        if hovered and hovered != sel:
            q, r, _ = hovered.get_qrs()
            col = (255,255,255) if (sel and sel.is_restricted()) else (200,200,255)
            self.__hex.draw_hexagon(screen, col, self.px(q, r), self.__hex_size, opacity=60 if col != (255,255,255) else 100)

        # Drawing the holes
        for tile in self.__all_tiles:
            if tile.get_hole():
                hole_val = tile.get_hole()
                hole_key = f'H{int(hole_val)}'
                if hole_key in self.__IMAGES:
                    q, r, _ = tile.get_qrs()
                    img = self.__IMAGES[hole_key]
                    screen.blit(img, img.get_rect(center=self.px(q, r)))

        # Drawing pieces (sprite selected according to the owner player)
        pawn_keys = {0:'Red', 1:'Blue', 2:'Green', 3:'Yellow'}
        for tile in self.__all_tiles:
            if tile.is_occupied():
                q, r, _ = tile.get_qrs()
                key = pawn_keys.get(tile.get_pawn().get_player(), 'Red')
                if key in self.__IMAGES:
                    img = self.__IMAGES[key]
                    screen.blit(img, img.get_rect(center=self.px(q, r)))

        # Indicators of possible movement (yellow circle = special case, gray = normal)
        if self.__gameManager.get_phase() == "MOVE":
            if self.__gameManager.get_selected_pawn() is not None:
                for tile in self.__gameManager.get_list_possible_move():
                    q, r, _ = tile.get_qrs()
                    color = "yellow" if tile.get_special() else "grey"
                    pos = self.px(q, r)
                    pygame.draw.circle(screen, color,(int(pos[0]), int(pos[1])), self.__hex_size // 3)

        screen.set_clip(None)

        # Side panel
        self.draw_right_panel(screen, right_rect)

        # Player cards + Turn pass
        self.draw_footer(screen, footer_rect)

        if self.__show_quit_confirm:
            self.draw_quit_popup(screen)

        if self.__gameManager.get_phase() == "GAME_OVER":
            cfg = self._director.game_config
            winner = self.__gameManager.get_winner()

            cfg["winner"] = winner

            if winner:
                cfg["winner_name"] = self.__player_names[winner.get_id()]
            else:
                cfg["winner_name"] = cfg.get("winner_name", "WINNER")
            cfg["final_level"] = self.__gameManager.get_current_level()
            cfg["final_pawn_counts"] = [len(player.get_pawn_list()) for player in self.__gameManager.get_players()]
            cfg["player_list"] = self.__player_names

            self._director.set_start(False)
            self._director.change_scene("victory")
            return

    def draw_dashed_line(self, surface, a, b):
        """
        Draw a dashed line between two points.

        Used to display the restricted border
        between board areas in two-player mode.

        Args:
            surface (pygame.Surface): Surface where the line is drawn.
            a : Start point of the line.
            b : End point of the line.
        """
        cfg = self._ui_config
        level = self.__gameManager.get_current_level()
        edge_color = cfg.line_board_color[(level - 1) % len(cfg.line_board_color)]

        dx, dy = b[0] - a[0], b[1] - a[1]
        length = (dx * dx + dy * dy) ** 0.5
        if length == 0:
            return
        dx, dy = dx / length, dy / length
        step = 12  # Spacing between dashes
        for i in range(6):
            s, e = i * step, i * step + 8
            p1 = (int(a[0] + dx * s), int(a[1] + dy * s))
            p2 = (int(a[0] + dx * min(e, length)), int(a[1] + dy * min(e, length)))
            pygame.draw.line(surface, edge_color, p1, p2, 2)

    def draw_hex_edges(self, surface):
        """
        Draw the connections between adjacent hexagonal tiles.

        Also draws an indicator circle on each tile.
        Restricted borders are drawn with dashed lines
        in two-player mode.

        Args:
            surface (pygame.Surface): Surface where the edges are drawn.
        """
        cfg = self._ui_config
        level = self.__gameManager.get_current_level()
        edge_color = cfg.line_board_color[(level - 1) % len(cfg.line_board_color)]

        tile_set = {(t.get_qrs()[0], t.get_qrs()[1]): t for t in self.__all_tiles}
        drawn = set()
        neighbors = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
        center_qr = (0, 0)

        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pa = self.px(q, r)

            for dq, dr in neighbors:
                nq, nr = q + dq, r + dr
                if (nq, nr) not in tile_set:
                    continue

                # Avoid drawing the same edge twice (we sort the pair)
                edge = tuple(sorted(((q, r), (nq, nr))))
                if edge in drawn:
                    continue
                drawn.add(edge)

                pb = self.px(nq, nr)
                # Edge between the central zone and the restricted zone in dotted lines in 2J
                if ((tile.is_restricted() and (nq, nr) == center_qr) or ((q, r) == center_qr and tile_set[(nq, nr)].is_restricted()))  and self.__n_players == 2:
                    self.draw_dashed_line(surface, (int(pa[0]), int(pa[1])), (int(pb[0]), int(pb[1])))
                else:
                    pygame.draw.line(surface, edge_color, (int(pa[0]), int(pa[1])), (int(pb[0]), int(pb[1])), 2)

        # Indicator point on each tile (larger if special case)
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pos = self.px(q, r)
            size = 10 if tile.get_special() else 5
            pygame.draw.circle(surface, edge_color, (int(pos[0]) + 1, int(pos[1])), size)

    @staticmethod
    def draw_icon_btn(screen, icon, rect, mouse):
        """
        Draw an icon button.

        Displays the icon if it exists,
        otherwise draws a fallback rectangle button.

        Args:
            screen (pygame.Surface): Main rendering surface.
            icon (pygame.Surface): Icon image to display.
            rect (pygame.Rect): Button rectangle.
            mouse (tuple): Current mouse position.
        """
        if icon:
            img = pygame.transform.smoothscale(icon, (rect.width, rect.height))
            img.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_MAX)
            screen.blit(img, rect.topleft)
        else:
            col = (255, 255, 255) if rect.collidepoint(mouse) else (140, 140, 160)
            pygame.draw.rect(screen, (20, 20, 35), rect, border_radius=6)
            pygame.draw.rect(screen, col, rect, 2, border_radius=6)

    def draw_header(self, screen, rect, mouse):
        """
        Draw the game header.

        Displays the quit button, settings button
        and the current game phase banner.

        Args:
            screen (pygame.Surface): Main rendering surface.
            rect (pygame.Rect): Header area.
            mouse (tuple): Current mouse position.
        """
        # QUIT/ SET buttons icons
        self.draw_icon_btn(screen, self.__icon_quit, self.__quit_rect, mouse)
        self.draw_icon_btn(screen, self.__icon_settings, self.__set_rect, mouse)

        # Centered Phase Banner
        phase = self.game_scene__phase()
        PHASE_KEY_MAP = {
            "PLACEMENT": "placement",
            "WAIT_DISK": "pick_a_disk",
            "SELECT_PAWN": "select_pawn",
            "MOVE": "move_pawn",
        }

        trad_key = PHASE_KEY_MAP.get(phase)
        if trad_key:
            label = self._director.trad.get_ui_word(trad_key)
            _, color = self._ui_config.PHASE_LABELS.get(phase, (phase, (200, 200, 200)))
        else:
            label, color = self._ui_config.PHASE_LABELS.get(phase, (phase, (200, 200, 200)))
        bw, bh = 440, 44
        box = pygame.Rect(0, 0, bw, bh)
        box.center = (screen.get_width() // 2, rect.centery)
        banner_surf = pygame.Surface((bw, bh), pygame.SRCALPHA)

        if self.__bg_widgets:
            scaled = pygame.transform.smoothscale(self.__bg_widgets, (bw, bh))
            banner_surf.blit(scaled, (0, 0))

        banner_surf.set_alpha(255)
        mask = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255), (0, 0, bw, bh), border_radius=8)
        banner_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        screen.blit(banner_surf, box.topleft)

        if self._ui_config.current_theme != "DEFAULT":
            pygame.draw.rect(screen, color, box, 2, border_radius=8)
        lbl = self._ui_config.font_phase.render(label, True, color)
        screen.blit(lbl, lbl.get_rect(center=box.center))

    def draw_hex_step(self, surface, cx, cy, r, number, state, font):
        """
        Draw a hexagonal step indicator.

        Used in the left panel to display
        the current board progression.

        Args:
            surface (pygame.Surface): Surface where the indicator is drawn.
            cx (int): Horizontal center of the hexagon.
            cy (int): Vertical center of the hexagon.
            r (int): Hexagon radius.
            number (int): Board number displayed inside the hexagon.
            state (str): Display state of the step.
            font (pygame.font): Font used to render the number.
        """
        pts = []
        for i in range(6):
            a = math.radians(90 + 60 * i)
            pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))

        if state == "done":
            pygame.draw.polygon(surface, self._ui_config.game_edge_done, pts)
            lbl = font.render(str(number), True, self._ui_config.game_edge_current)
        elif state == "current":
            pygame.draw.polygon(surface, self._ui_config.game_edge_current, pts)
            pygame.draw.polygon(surface, self._ui_config.game_edge_done, pts, 2)
            lbl = font.render(str(number), True, self._ui_config.game_edge_done)
        else:
            pygame.draw.polygon(surface, self._ui_config.game_edge_next, pts)
            pygame.draw.polygon(surface, self._ui_config.game_edge_done, pts, 1)
            lbl = font.render(str(number), True, self._ui_config.game_edge_done)

        surface.blit(lbl, lbl.get_rect(center=(int(cx), int(cy))))

    def draw_left_panel(self, screen, rect):
        """
        Draw the left progression panel.

        Displays the current board progression,
        board numbers and the current level counter.

        Args:
            screen (pygame.Surface): Main rendering surface.
            rect (pygame.Rect): Left panel area.
        """

        # Values
        level, max_l = self.__gameManager.get_current_level(), self.__n_boards

        # Style Loading
        cfg = self._ui_config

        # Geometry
        hex_r = min(18, (rect.width - 16) // 2)
        connector_h = 22
        step_h = int(hex_r * 2.1) + connector_h
        total_h = step_h * max_l - connector_h

        # Vertical centering
        label_h = 28
        counter_h = 22
        used_h = label_h + total_h + counter_h + 24

        y_start = rect.y + max(16, (rect.height - used_h) // 2)

        hex_top = y_start + label_h + hex_r + 4
        counter_y = hex_top + (max_l - 1) * step_h + hex_r + 12

        # Box aligned with the content + vertical padding
        pad = 5
        panel_w = rect.width - 75
        panel_x = rect.x - panel_w + 125
        panel_y = y_start - pad - 10
        panel_h = (counter_y + 30) - panel_y + pad

        # cx centered on the black background
        cx = panel_x + panel_w // 2

        # Background
        panel_surf = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)

        if self.__bg_widgets:
            rotated = pygame.transform.rotate(self.__bg_widgets, 90)

            if self._ui_config.current_theme == "DEFAULT":
                big_w = int(panel_w)
                big_h = int(panel_h)
                scaled = pygame.transform.smoothscale(rotated, (big_w, big_h))
                ox = (big_w - panel_w) // 2
                oy = (big_h - panel_h) // 2
                panel_surf.blit(scaled, (-ox, -oy))
            else:
                scaled = pygame.transform.smoothscale(rotated, (panel_w, panel_h))
                panel_surf.blit(scaled, (0, 0))

        mask = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(mask, (255, 255, 255), (0, 0, panel_w, panel_h), border_radius=12)
        panel_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        screen.blit(panel_surf, (panel_x, panel_y))

        # Board
        lbl = self._ui_config.font_board.render(
            self._director.trad.get_ui_word('board'),
            True,
            self._ui_config.game_progress_on
        )

        screen.blit(lbl, lbl.get_rect(center=(cx, y_start + 8)))

        for i in range(max_l):
            board_num = i + 1
            cy_hex = hex_top + i * step_h

            color = cfg.game_progress_on

            # Connector before the hexagon
            if i > 0:
                cy_prev = cy_hex - step_h
                line_y1 = int(cy_prev + hex_r + 2)
                line_y2 = int(cy_hex - hex_r - 2)
                pygame.draw.line(screen, color,(cx, line_y1), (cx, line_y2), 2)

            # State of the hexagon
            if board_num < level:
                state = "done"
            elif board_num == level:
                state = "current"
            else:
                state = "todo"

            self.draw_hex_step(screen, cx, cy_hex, hex_r, board_num, state, cfg.font_step)

        # X & Y Counter
        counter_y = hex_top + (max_l - 1) * step_h + hex_r + 12
        ctr = cfg.font_counter.render(f"{level}  /  {max_l}", True, color)
        screen.blit(ctr, ctr.get_rect(center=(cx, counter_y)))

    def draw_right_panel(self, screen, rect):
        """
        Draw the right disk panel.

        Displays the current player's disks
        or the active disk depending on the current phase.

        Args:
            screen (pygame.Surface): Main rendering surface.
            rect (pygame.Rect): Right panel area.
        """
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        screen.blit(surf, rect.topleft)

        player = self.__gameManager.get_current_player()
        disks = player.get_disk_list()
        phase = self.game_scene__phase()
        active_val = self.__gameManager.get_disk_value()
        mouse_pos = pygame.mouse.get_pos()
        self.__disk_rects = []

        if disks is None:
            return

        if active_val is not None and phase in ("SELECT_PAWN", "MOVE", "END_TURN"):
            big = min(rect.width - 40, 100)
            br = pygame.Rect(rect.x + (rect.width - big) // 2, rect.y + 35, big, big)
            key = f'D{active_val}'
            if key in self.__IMAGES:
                screen.blit(pygame.transform.smoothscale(self.__IMAGES[key], (big, big)), br.topleft)
            else:
                # Fallback text if the sprite is not available
                screen.blit(self._ui_config.font_phase.render(f"VALUE  {active_val}", True, (255, 210, 80)),
                        self._ui_config.font_phase.render(f"VALUE  {active_val}", True, (255, 210, 80)).get_rect(
                            centerx=rect.x + rect.width // 2, top=br.bottom + 6))
        else:
            # Disk grid (1 per row)
            disk_size = min(75, rect.width - 20)
            padding = 10
            per_row = 1
            total_row_w = per_row * disk_size + (per_row - 1) * padding
            sx = rect.x + (rect.width - total_row_w) // 2
            sy = rect.y + 38

            for i, disk in enumerate(disks):
                col, row = i % per_row, i // per_row
                dx = sx + col*(disk_size+padding)
                dy = sy + row*(disk_size+padding)
                disk_rect = pygame.Rect(dx, dy, disk_size, disk_size)
                self.__disk_rects.append((disk_rect, i))

                hovered = disk_rect.collidepoint(mouse_pos)
                clickable = phase == "WAIT_DISK" and disk.is_hidden()

                if hovered:
                    # Hover highlighting (only in the disc selection phase)
                    glow = pygame.Surface((disk_size + 10, disk_size + 10), pygame.SRCALPHA)
                    screen.blit(glow, (dx - 5, dy - 5))
                    pygame.Rect(dx - 3, dy - 3, disk_size + 6, disk_size + 6)
                if phase == "PLACEMENT":
                    key = f'D{disk.get_value()}'
                else:
                    key = 'D_return' if disk.is_hidden() else f'D{disk.get_value()}'
                if key in self.__IMAGES:
                    if hovered and clickable:
                        # Zoom at hover
                        zoom = disk_size + 12
                        img = pygame.transform.smoothscale(self.__IMAGES[key], (zoom, zoom))
                        screen.blit(img, (dx - 6, dy - 6))
                    else:
                        img = pygame.transform.smoothscale(self.__IMAGES[key], (disk_size, disk_size))
                        screen.blit(img, (dx, dy))
                else:
                    surf = pygame.Surface((disk_size, disk_size), pygame.SRCALPHA)
                    screen.blit(surf, (dx, dy))

    def draw_footer(self, screen, rect):
        """
        Draw the footer player panel.

        Displays all player cards, pawn counters,
        player states and the pass turn button.

        Args:
            screen (pygame.Surface): Main rendering surface.
            rect (pygame.Rect): Footer area.
        """
        surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        screen.blit(surf, rect.topleft)

        cfg = self._ui_config
        players = self.__gameManager.get_players()
        n = len(players)

        pass_btn_w = 160
        usable_w = rect.width - pass_btn_w - 24
        card_w = (usable_w - (n - 1) * 8) // n
        card_h = rect.height - 16
        pad_y = rect.y + 8

        pawn_keys = {0: 'Red', 1: 'Blue', 2: 'Green', 3: 'Yellow'}

        for i, player in enumerate(players):
            active = (i == self.__gameManager.get_current_player().get_id())
            p_color = cfg.dead_color if player.is_eliminated() else cfg.player_colors[i]
            cx = rect.x + 8 + i * (card_w + 8)
            box = pygame.Rect(cx, pad_y, card_w, card_h)

            pygame.draw.rect(screen, cfg.game_card_player if active else cfg.game_card_idle, box, border_radius=8)

            if self.__bg_player:
                scaled = pygame.transform.smoothscale(self.__bg_player, (card_w, card_h))

                card_surf = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
                card_surf.blit(scaled, (0, 0))

                mask = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
                pygame.draw.rect(mask, (255, 255, 255), (0, 0, card_w, card_h), border_radius=8)
                card_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

                screen.blit(card_surf, box.topleft)

            pygame.draw.rect(screen, p_color, box, 2, border_radius=8)

            # Image of the player on the right side
            icon_size = card_h - 12
            pawn_key = pawn_keys.get(i, 'Red')
            icon_x = cx + card_w - icon_size - 6
            icon_y = pad_y + 6

            if pawn_key in self.__IMAGES:
                icon = pygame.transform.smoothscale(self.__IMAGES[pawn_key], (icon_size, icon_size))
                # Gray if he is eliminated
                if player.is_eliminated():
                    icon.set_alpha(80)
                screen.blit(icon, (icon_x, icon_y))
            else:
                # Fallback circle of the player’s color
                pygame.draw.circle(
                    screen, p_color,
                    (icon_x + icon_size // 2, icon_y + icon_size // 2),
                    icon_size // 2 - 2
                )

            pawn_count = len(player.get_pawn_list())

            numb = self._ui_config.font_ui.render(str(pawn_count) + " x ",True,(100, 100, 130))
            numb_x = cx + card_w - icon_size - 28
            numb_y = (icon_y + icon_size) - numb.get_height()

            screen.blit(numb, (numb_x, numb_y))

            # Left side text
            text_max_x = icon_x - 6

            # Color pastille + name
            dot_x, dot_y = cx + 14, pad_y + 16
            pygame.draw.circle(screen, p_color, (dot_x, dot_y), 6)

            nm = self._ui_config.font_ui.render(self.__player_names[i], True, p_color)
            # Clip if the name overflows
            nm_rect = nm.get_rect(left=cx + 26, centery=dot_y)
            if nm_rect.right > text_max_x:
                clip = pygame.Rect(nm_rect.left, nm_rect.top, text_max_x - nm_rect.left, nm_rect.height)
                screen.set_clip(clip)
            screen.blit(nm, nm_rect)
            screen.set_clip(None)

            status_y = pad_y + 30
            if player.is_eliminated():
                lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('eliminated'), True, cfg.eliminated_color)
            elif active:
                if self.__blink_visible:
                    lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('your_turn'), True, cfg.your_turn_color_on)
                else:
                    lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('waiting'), True, cfg.game_card_player)
            else:
                lbl = cfg.font_ui.render(self._director.trad.get_ui_word('waiting'), True, cfg.game_waiting)

            screen.blit(lbl, (cx + 26, status_y))

            # PASS TURN button
            bx = rect.right - pass_btn_w - 8
            btn = pygame.Rect(bx, pad_y, pass_btn_w, card_h)

            can_pass = self.__gameManager.get_can_pass()

            btn_surf = pygame.Surface((pass_btn_w, card_h), pygame.SRCALPHA)
            pygame.draw.rect(btn_surf, self._ui_config.game_btn_pass_turn_bg if can_pass else (20, 20, 35, 180), (0, 0, pass_btn_w, card_h), border_radius=8)
            pygame.draw.rect(btn_surf, self._ui_config.game_btn_pass_turn, (0, 0, pass_btn_w, card_h), 2, border_radius=8)
            screen.blit(btn_surf, btn.topleft)

            lbl = self._ui_config.font_ui.render(self._director.trad.get_ui_word('pass_turn'), True, self._ui_config.game_btn_pass_turn)
            screen.blit(lbl, lbl.get_rect(center=btn.center))
            self.__pass_turn_rect = btn

    def draw_quit_popup(self, screen):
        """
        Draw the quit confirmation popup.

        Displays a dark overlay, confirmation message
        and yes/no buttons.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        w, h = screen.get_size()

        cfg = self._ui_config

        # Overlay sombre
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        # Centered Dialog
        bw2, bh2 = 520, 260
        box = pygame.Rect(0, 0, bw2, bh2)

        box.center = (w // 2, h // 2)

        # Menu background in the popup
        raw_path = self._ui_config.asset_files['BG_sad']
        bg_path = self._utils.get_path(raw_path)

        if os.path.isfile(bg_path):
            popup_bg = pygame.image.load(bg_path).convert()

            # Scale "cover" to fill the entire rectangle without black stripes
            iw, ih = popup_bg.get_size()
            ratio = max(bw2 / iw, bh2 / ih)

            nw, nh = int(iw * ratio), int(ih * ratio)
            popup_bg = pygame.transform.smoothscale(popup_bg, (nw, nh))

            # Centered Crop
            crop_x = (nw - bw2) // 2
            crop_y = (nh - bh2) // 2

            popup_bg = popup_bg.subsurface((crop_x, crop_y, bw2, bh2))

            # Rounded surface
            bg_surf = pygame.Surface((bw2, bh2), pygame.SRCALPHA)

            # Rounded bottom
            pygame.draw.rect(bg_surf, (255, 255, 255), (0, 0, bw2, bh2), border_radius=14)

            # Blit image
            bg_surf.blit(popup_bg, (0, 0))

            # Clean rounded mask
            mask = pygame.Surface((bw2, bh2), pygame.SRCALPHA)
            pygame.draw.rect(mask, (255, 255, 255), (0, 0, bw2, bh2), border_radius=14)

            bg_surf.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

            screen.blit(bg_surf, box.topleft)

        else:
            pygame.draw.rect(screen, cfg.game_popup_bg, box, border_radius=14)

        pygame.draw.rect(screen, cfg.game_popup_border, box, 2, border_radius=14)

        msg = cfg.font_popup.render(self._director.trad.get_ui_word('are_you_sure'), True, (255, 255, 255))
        msg_rect = msg.get_rect(center=(w // 2, box.top + 70))

        shadow = cfg.font_popup.render(self._director.trad.get_ui_word('are_you_sure'), True, (0, 0, 0))
        screen.blit(shadow, (msg_rect.x + 2, msg_rect.y + 2))
        screen.blit(msg, msg_rect)

        bw3, bh3 = 140, 48

        # Yes button
        self.__confirm_yes_rect = pygame.Rect(0, 0, bw3, bh3)
        self.__confirm_yes_rect.center = (w // 2 - 95, box.top + 185)

        # No button
        self.__confirm_no_rect = pygame.Rect(0, 0, bw3, bh3)
        self.__confirm_no_rect.center = (w // 2 + 95, box.top + 185)

        mouse = pygame.mouse.get_pos()

        for rect, label in ((self.__confirm_yes_rect,self._director.trad.get_ui_word('yes')), (self.__confirm_no_rect, self._director.trad.get_ui_word('no'))):

            hovered = rect.collidepoint(mouse)

            # Menu-style background
            btn_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

            pygame.draw.rect(btn_surf,(20, 20, 35, 180), (0, 0, rect.width, rect.height), border_radius=10)
            pygame.draw.rect(btn_surf, (140, 140, 160),(0, 0, rect.width, rect.height),2, border_radius=10)
            if hovered:
                pygame.draw.rect(btn_surf, (255, 255, 255),(0, 0, rect.width, rect.height), 2, border_radius=10)

            screen.blit(btn_surf, rect.topleft)

            txt = self._ui_config.font_ui.render(label, True, (255, 255, 255))
            screen.blit(txt, txt.get_rect(center=rect.center))

    def game_scene__phase(self):
        """
        Returns the current game phase from the game manager.

        Delegates to GameManager to ensure the phase is always
        up-to-date without storing a stale local copy.
        """
        return self.__gameManager.get_phase()