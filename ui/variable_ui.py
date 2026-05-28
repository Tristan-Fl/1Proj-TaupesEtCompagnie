import pygame

from ui.translation import Translation


class UIConfig:
    """
    User interface configuration manager.

    Stores all UI settings used by the game such as
    fonts, colors, layouts, button settings,
    zoom values and theme assets.

    Also handles theme application and asset retrieval.

    Attributes:
        trad (Translation): Translation manager.

        current_theme (str): Currently applied theme.
        asset_files (dict): Asset paths for the active theme.

        player_colors (list): Colors used for players.
        COLORS (dict): Colors used for board tiles.
        PHASE_LABELS (dict): Labels and colors for game phases.
    """
    def __init__(self):
        """
        Initializes all UI settings, fonts, colors,
        layouts, themes and asset paths.
        """
        # Font
        self.font_title = pygame.font.Font(None, 90)

        self.font_btn = pygame.font.Font(None, 42)
        self.font_ui = pygame.font.Font(None, 28)
        self.font_phase = pygame.font.Font(None, 30)
        self.font_board = pygame.font.Font(None, 20)
        self.font_step = pygame.font.Font(None, 26)
        self.font_counter = pygame.font.Font(None, 24)
        self.font_popup = pygame.font.Font(None, 38)

        self.H1 = pygame.font.Font(None, 42)
        self.H2 = pygame.font.Font(None, 38)
        self.H3 = pygame.font.Font(None, 30)

        # Layout
        self.header_h = 52
        self.footer_h = 80
        self.left_w = 160
        self.right_w = 150

        # Icons
        self.icon_size = 34

        # Space title
        self.spaceTilte = 0.22

        # Settings
        self.slider_knob_radius = 8

        # Bases colors
        self.white_color_100 = (255, 255, 255)
        self.white_color_50 = (255, 255, 255, 50)
        self.black_color_100 = (0, 0, 0)
        self.black_color_50 = (0, 0, 0, 50)
        self.black_color_0 = (0, 0, 0, 0)
        self.brown_color_100 = (101, 47, 10)
        self.creme_color_100 = (235, 215, 175)
        self.grey_color_100 = (180, 160, 120)
        self.grey_darker_color_100 = (30, 30, 30)
        self.green_color_100 = (50, 140, 90)
        self.green_light_color_100 = (80, 220, 140)
        self.black_grey_color_100 = (35, 40, 50)
        self.blue_night_color_100 = (20, 20, 38)
        self.blue_light_color_100 = (102, 255, 255)
        self.red_color_100 = (255, 28, 28)
        self.blue_green_100 = (27, 254, 182)
        self.blue_grey_100 = (143, 204, 255)
        self.yellow_color_100 = (228, 255, 71)

        # Color playeurs
        self.player_colors = [(220, 70, 70), (70, 120, 220), (70, 200, 70), (220, 190, 60)]
        self.dead_color = (128, 128, 128)
        self.your_turn_color_on = (255, 210, 50)
        self.your_turn_color_off = (0, 0, 0)
        self.eliminated_color = (170, 170, 170)

        # Color game
        self.game_bg = self.blue_night_color_100
        self.game_panel_bg = (12, 12, 28, 200)
        self.game_panel_border = (60, 60, 100, 180)
        self.game_panel_label = (80, 80, 110)
        self.game_progress_on = self.brown_color_100
        self.game_progress_off = (35, 35, 58)
        self.game_hover_color = (200, 200, 255)
        self.game_btn_hover = self.white_color_100
        self.game_btn_normal = (140, 140, 160)
        self.game_phase_bg = self.blue_night_color_100
        self.game_card_player = (45, 32, 65)
        self.game_card_idle = (25, 25, 45)
        self.game_waiting = (100, 100, 130)
        self.game_popup_bg = self.blue_night_color_100
        self.game_popup_border = (80, 80, 140)
        self.game_confirm_yes = (180, 50, 50)
        self.game_confirm_no = (50, 130, 50)
        self.game_disk_active = (255, 210, 80)
        self.game_edge_color = self.brown_color_100
        self.game_edge_current = self.creme_color_100
        self.game_edge_done = self.brown_color_100
        self.game_edge_next = self.grey_color_100
        self.game_btn_pass_turn = self.brown_color_100
        self.game_btn_pass_turn_bg = self.creme_color_100

        # Color credits
        self.text_secondary = (160, 160, 190)
        self.text_dim = (100, 100, 130)
        self.color_accent = (100, 180, 255)
        self.color_gold = (220, 190, 60)

        self.text_muted = (180, 180, 200)

        self.line_board_color = [self.brown_color_100, self.red_color_100, self.creme_color_100,self.blue_grey_100]
        self.win_color_100 = (245, 245, 245)
        self.color_success = (80, 255, 120)

        self.trad = Translation()

        # Hexagonal box colors
        self.COLORS = {
            'normal': self.grey_darker_color_100,
            'hole': self.grey_darker_color_100,
            'special': (255, 255, 0),
            'occupied': self.grey_darker_color_100,
        }

        # Game phase labels and colors
        self.PHASE_LABELS = {
            'PLACEMENT': (self.trad.get_ui_word('placement'), self.brown_color_100),
            'WAIT_DISK': (self.trad.get_ui_word('pick_a_disk'), self.brown_color_100),
            'SELECT_PAWN': (self.trad.get_ui_word('select_pawn'), self.brown_color_100),
            'MOVE': (self.trad.get_ui_word('move_pawn'), self.brown_color_100),
        }

        # Bouton color
        self.error = (255, 80, 80)

        # Boutons
        self.btn_w, self.btn_h = 320, 60
        self.btn_texts_color = self.white_color_100
        self.spacing = 18
        self.margin_left = 60
        self.target_offset = 20
        self.anim_speed = 0.18

        # Zoom by scene
        self.welcome_zoom = 1.0
        self.menu_zoom = 1.10
        self.settings_zoom = 1.20
        self.themes_zoom = 1.20
        self.version_zoom = 1.20
        self.network_zoom = 1.30
        self.ai_zoom = 1.30
        self.mode_zoom = 1.40
        self.custom_zoom = 1.50
        self.players_zoom = 1.60
        self.orientation_zoom = 1.70
        self.loading_zoom = 1.80
        self.game_zoom = 1.0
        self.victory_zoom = 1.45
        self.credits_zoom = 1.20

        self.current_theme = "DEFAULT"
        self.asset_files = self.get_asset_files(self.current_theme)

        self.trad = Translation()

        self.asset_files = self.get_asset_files("DEFAULT")

    def get_tile_color(self, tile):
        """
        Returns the display color of a tile.

        The color depends on the tile state:
        hole, special tile, occupied tile or normal tile.

        Args:
            tile: Tile object to analyze.

        Returns:
            tuple: RGB color of the tile.
        """
        if tile.get_hole():
            return self.COLORS['hole']
        elif tile.get_special():
            return self.COLORS['special']
        elif tile.is_occupied():
            return self.COLORS['occupied']
        return self.COLORS['normal']

    @staticmethod
    def get_asset_files(theme: str) -> dict:
        """
        Returns all asset paths associated with a theme.

        Args:
            theme (str): Theme name.

        Returns:
            dict: Asset paths indexed by asset name.
        """
        THEME_FOLDERS = {
            "DEFAULT": "taupes",
            "AGENTS": "agents"
        }
        base = f"ui/assets/{THEME_FOLDERS[theme]}"
        return {
            'Red': f'{base}/pawns/red.png',
            'Yellow': f'{base}/pawns/yellow.png',
            'Blue': f'{base}/pawns/blue.png',
            'Green': f'{base}/pawns/green.png',
            'H1': f'{base}/holes/H1.png',
            'H2': f'{base}/holes/H2.png',
            'H3': f'{base}/holes/H3.png',
            'H4': f'{base}/holes/H4.png',
            '1_en' : f'{base}/manual/en/1_en.jpg',
            '2_en': f'{base}/manual/en/2_en.jpg',
            '3_en': f'{base}/manual/en/3_en.jpg',
            '1_fr': f'{base}/manual/fr/1_fr.jpg',
            '2_fr': f'{base}/manual/fr/2_fr.jpg',
            '3_fr': f'{base}/manual/fr/3_fr.jpg',
            'D_return': f'{base}/disks/D_return.png',
            'D0': f'{base}/disks/D0.png',
            'D1': f'{base}/disks/D1.png',
            'D2': f'{base}/disks/D2.png',
            'D3': f'{base}/disks/D3.png',
            'D4': f'{base}/disks/D4.png',
            'D5': f'{base}/disks/D5.png',
            'BG_menu': f'{base}/backgrounds/menu.png',
            'BG_widgets': f'{base}/backgrounds/widgets.png',
            'BG_cover': f'{base}/backgrounds/cover.png',
            'BG_game': f'{base}/backgrounds/game.png',
            'BG_player': f'{base}/backgrounds/player.png',
            'BG_sad': f'{base}/backgrounds/sad.png',
            "BG_win": f'{base}/backgrounds/win.png',
            'quit': f'ui/assets/arrow-right-from-bracket-solid.png',
            'set': f'ui/assets/gear-solid.png',
            'B1': f'{base}/boards/B1.png',
            'B2': f'{base}/boards/B2.png',
            'B3': f'{base}/boards/B3.png',
            'B4': f'{base}/boards/B4.png',
            'custom': f'{base}/boards/custom.png'

        }

    @staticmethod
    def get_theme_music(theme: str) -> str:
        """
        Returns the background music path associated with a theme.

        Args:
            theme (str): Theme name.

        Returns:
            str: Music file path.
        """
        music_files = {
            "DEFAULT": "ui/assets/audio/music/classic.mp3",
            "AGENTS": "ui/assets/audio/music/agents.mp3",
        }
        return music_files.get(theme, "ui/assets/audio/music/classic.mp3")

    def apply_theme(self, theme: str):
        """
        Applies a graphical theme to the user interface.

        Updates colors, asset paths,
        game interface colors and phase labels.

        Args:
            theme (str): Theme name to apply.
        """
        self.current_theme = theme
        self.asset_files = self.get_asset_files(theme)
        if theme == "AGENTS":
            self.game_bg = (10, 15, 25)
            self.game_progress_on = self.green_light_color_100
            self.game_edge_color = self.green_light_color_100
            self.game_btn_pass_turn = self.green_light_color_100
            self.game_edge_current = self.green_color_100
            self.game_edge_done = self.green_light_color_100
            self.game_edge_next = self.black_grey_color_100
            self.game_btn_pass_turn_bg = self.green_color_100
            self.line_board_color = [self.green_light_color_100, self.blue_light_color_100, self.creme_color_100,self.yellow_color_100]
            self.PHASE_LABELS['PLACEMENT'] = ("PLACEMENT", (100, 200, 255))
            self.PHASE_LABELS['WAIT_DISK'] = ("WAIT DISK", (255, 200, 80))
            self.PHASE_LABELS['SELECT_PAWN'] = ("SELECT PAWN", (180, 120, 255))
            self.PHASE_LABELS['MOVE'] = ("MOVE", (100, 255, 150))
        # DEFAULT
        else:
            self.game_bg = self.blue_night_color_100
            self.game_progress_on = self.brown_color_100
            self.game_edge_color = self.brown_color_100
            self.game_btn_pass_turn = self.brown_color_100
            self.game_edge_current = self.creme_color_100
            self.game_edge_done = self.brown_color_100
            self.game_edge_next = self.grey_color_100
            self.game_btn_pass_turn_bg = self.creme_color_100
            self.line_board_color = [self.brown_color_100, self.red_color_100, self.creme_color_100,self.blue_grey_100]
            self.PHASE_LABELS['PLACEMENT'] = ("PLACEMENT", self.brown_color_100)
            self.PHASE_LABELS['WAIT_DISK'] = ("WAIT DISK", self.brown_color_100)
            self.PHASE_LABELS['SELECT_PAWN'] = ("SELECT PAWN", self.brown_color_100)
            self.PHASE_LABELS['MOVE'] = ("MOVE", self.brown_color_100)
