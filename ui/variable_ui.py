import pygame


class UIConfig:
    def __init__(self):
        # Layout
        self.header_h = 52
        self.footer_h = 80
        self.left_w = 160
        self.right_w = 150

        # Espace titre / boutons
        self.spaceTilte = 0.22
        self.font_title = pygame.font.Font(None, 90)

        # Boutons
        self.btn_w, self.btn_h = 320, 60
        self.spacing = 18
        self.margin_left = 60
        self.target_offset = 20
        self.anim_speed = 0.18

        # Zoom par scène
        self.current_zoom = 1.0
        self.target_zoom  = 1.0

        self.welcome_zoom = 1.0
        self.menu_zoom = 1.15
        self.settings_zoom = 1.35
        self.theme_zoom = 1.35
        self.mode_zoom = 1.45
        self.custom_zoom = 1.75
        self.players_zoom = 2.0
        self.version_zoom = 2.2
        self.network_zoom = 2.5
        self.orientation_zoom = 2.8
        self.loading_zoom = 4.0
        self.game_zoom = 1.0
        self.victory_zoom = 1.45


        # Couleurs joueurs
        self.player_colors = [(220, 70, 70), (70, 120, 220), (70, 200, 70), (220, 190, 60)]
        self.dead_color = (128, 128, 128)
        self.your_turn_color = (255, 210, 50)
        self.eliminated_color = (170, 170, 170)

        # Dimensions écran (mis à jour dans draw)
        self.w = 0
        self.h = 0

        self.asset_files = self.get_asset_files("DEFAULT")

        # Couleurs des cases hexagonales
        self.COLORS = {
            'normal': (30, 30, 30),
            'hole': (30, 30, 30),
            'special': (255, 255, 0),
            'occupied': (30, 30, 30),
        }

        # Labels et couleurs des phases de jeu
        self.PHASE_LABELS = {
            'PLACEMENT': ("PLACEMENT", (100, 200, 255)),
            'WAIT_DISK': ("PICK A DISK", (255, 200, 80)),
            'SELECT_PAWN': ("SELECT PAWN", (180, 120, 255)),
            'MOVE': ("MOVE PAWN", (100, 255, 150)),
        }

    def get_tile_color(self, tile):
        if tile.get_hole():
            return self.COLORS['hole']
        elif tile.get_special():
            return self.COLORS['special']
        elif tile.is_occupied():
            return self.COLORS['occupied']
        return self.COLORS['normal']

    def get_asset_files(self, theme: str) -> dict:
        THEME_FOLDERS = {
            "DEFAULT": "taupes",
            "AGENTS": "agents",
            "SPY": "cute",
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
            'D_return': f'{base}/disks/disk_return.png',
            'D0': f'{base}/disks/disk0.png',
            'D1': f'{base}/disks/disk1.png',
            'D2': f'{base}/disks/disk2.png',
            'D3': f'{base}/disks/disk3.png',
            'D4': f'{base}/disks/disk4.png',
            'D5': f'{base}/disks/disk5.png',
            'BG_menu': f'{base}/backgrounds/menu.png',
            'BG_game': f'{base}/backgrounds/game.png',
            'B1': f'{base}/boards/B1.png',
            'B2': f'{base}/boards/B2.png',
            'B3': f'{base}/boards/B3.png',
            'B4': f'{base}/boards/B4.png',
            'custom': f'{base}/boards/custom.png',
        }