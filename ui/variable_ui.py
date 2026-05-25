import pygame

from ui.translation import Translation


class UIConfig:
    def __init__(self):

        self.trad = Translation()
        # Layout
        self.header_h = 52
        self.footer_h = 80
        self.left_w = 160
        self.right_w = 150

        # Icons
        self.icon_size = 34

        # Espace titre
        self.spaceTilte = 0.22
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
        self.H3 = pygame.font.Font(None, 28)

        # Boutons
        self.btn_texts_color = (255, 255, 255)
        self.btn_w, self.btn_h = 320, 60
        self.spacing = 18
        self.margin_left = 60
        self.target_offset = 20
        self.anim_speed = 0.18

        # Zoom par scène
        self.welcome_zoom = 1.0
        self.menu_zoom = 1.10
        self.settings_zoom = 1.20
        self.theme_zoom = 1.20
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

        # Couleurs joueurs
        self.player_colors = [(220, 70, 70), (70, 120, 220), (70, 200, 70), (220, 190, 60)]
        self.dead_color = (128, 128, 128)
        self.your_turn_color_on = (255, 210, 50)
        self.your_turn_color_off = (0, 0, 0)
        self.eliminated_color = (170, 170, 170)

        # Couleurs game
        self.game_bg = (20, 20, 35)
        self.game_panel_bg = (12, 12, 28, 200)
        self.game_panel_border = (60, 60, 100, 180)
        self.game_panel_label = (80, 80, 110)
        self.game_progress_on = (101, 47, 10)
        self.game_progress_off = (35, 35, 58)
        self.game_btn_hover = (255, 255, 255)
        self.game_btn_normal = (140, 140, 160)
        self.game_phase_bg = (20, 20, 38)
        self.game_card_player = (45, 32, 65)
        self.game_card_idle = (25, 25, 45)
        self.game_waiting = (100, 100, 130)
        self.game_popup_bg = (20, 20, 38)
        self.game_popup_border = (80, 80, 140)
        self.game_confirm_yes = (180, 50, 50)
        self.game_confirm_no = (50, 130, 50)
        self.game_disk_active = (255, 210, 80)
        self.game_edge_color = (101, 47, 10)
        self.game_creme = (235, 215, 175)
        self.game_brown = (101, 47, 10)
        self.game_grey = (180, 160, 120)
        self.game_btn_pass_turn = (101, 47, 10)
        self.game_btn_pass_turn_bg = (235, 215, 175)
        self.line_board_color = [(235, 215, 175), (101, 47, 10), (235, 215, 175), (235, 215, 175)]

        # Bouton color
        self.error = (255, 80, 80)

        # Settings
        self.slider_knob_radius = 8

        self.current_theme = "DEFAULT"
        self.asset_files = self.get_asset_files(self.current_theme)

        # Couleurs des cases hexagonales
        self.COLORS = {
            'normal': (30, 30, 30),
            'hole': (30, 30, 30),
            'special': (255, 255, 0),
            'occupied': (30, 30, 30),
        }

        # Labels et couleurs des phases de jeu
        self.PHASE_LABELS = {
            'PLACEMENT': (self.trad.get_ui_word('placement'), (101, 47, 10)),
            'WAIT_DISK': (self.trad.get_ui_word('pick_a_disk'), (101, 47, 10)),
            'SELECT_PAWN': (self.trad.get_ui_word('select_pawn'), (101, 47, 10)),
            'MOVE': (self.trad.get_ui_word('move_pawn'), (101, 47, 10)),
        }

        self.asset_files = self.get_asset_files("DEFAULT")

    def get_tile_color(self, tile):
        if tile.get_hole():
            return self.COLORS['hole']
        elif tile.get_special():
            return self.COLORS['special']
        elif tile.is_occupied():
            return self.COLORS['occupied']
        return self.COLORS['normal']

    @staticmethod
    def get_asset_files(theme: str) -> dict:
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
            'quit': f'ui/assets/arrow-right-from-bracket-solid.png',
            'set': f'ui/assets/gear-solid.png',
            'B1': f'{base}/boards/B1.png',
            'B2': f'{base}/boards/B2.png',
            'B3': f'{base}/boards/B3.png',
            'B4': f'{base}/boards/B4.png',
            'custom': f'{base}/boards/custom.png',
            'win_classic': f'{base}/win_classic.png',
            'win_spy': f'{base}/win_spy.png',

        }

    @staticmethod
    def get_theme_music(theme: str) -> str:
        music_files = {
            "DEFAULT": "ui/assets/audio/music/classic.mp3",
            "AGENTS": "ui/assets/audio/music/agents.mp3",
        }
        return music_files.get(theme, "ui/assets/audio/music/classic.mp3")

    def apply_theme(self, theme: str):
        self.current_theme = theme
        self.asset_files = self.get_asset_files(theme)
        if theme == "AGENTS":
            self.game_bg = (10, 15, 25)
            self.game_progress_on = (80, 220, 140)
            self.game_edge_color = (80, 220, 140)
            self.game_btn_pass_turn = (80, 220, 140)
            self.game_creme = (50, 140, 90)
            self.game_brown = (80, 220, 140)
            self.game_grey = (35, 40, 50)
            self.game_btn_pass_turn_bg = (50, 140, 90)
            self.PHASE_LABELS['PLACEMENT'] = ("PLACEMENT", (100, 200, 255))
            self.PHASE_LABELS['WAIT_DISK'] = ("WAIT DISK", (255, 200, 80))
            self.PHASE_LABELS['SELECT_PAWN'] = ("SELECT PAWN", (180, 120, 255))
            self.PHASE_LABELS['MOVE'] = ("MOVE", (100, 255, 150))
        # DEFAULT
        else:
            self.game_bg = (20, 20, 35)
            self.game_progress_on = (101, 47, 10)
            self.game_edge_color = (101, 47, 10)
            self.game_btn_pass_turn = (101, 47, 10)
            self.game_creme = (235, 215, 175)
            self.game_brown = (101, 47, 10)
            self.game_grey = (180, 160, 120)
            self.game_btn_pass_turn_bg = (235, 215, 175)
            self.PHASE_LABELS['PLACEMENT'] = ("PLACEMENT", (101, 47, 10))
            self.PHASE_LABELS['WAIT_DISK'] = ("WAIT DISK", (101, 47, 10))
            self.PHASE_LABELS['SELECT_PAWN'] = ("SELECT PAWN", (101, 47, 10))
            self.PHASE_LABELS['MOVE'] = ("MOVE", (101, 47, 10))
