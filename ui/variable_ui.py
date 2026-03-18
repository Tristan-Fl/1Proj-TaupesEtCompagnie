import pygame


class UIConfig:
    def __init__(self):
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
        self.orientation_zoom = 2.5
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

        # Assets du jeu
        self.asset_files = {
            'pawn_red': 'assets/pawn/pion_rouge.png',
            'pawn_yellow': 'assets/pawn/pion_jaune.png',
            'pawn_blue': 'assets/pawn/pion_bleu.png',
            'pawn_green': 'assets/pawn/pion_vert.png',
            'hole': 'assets/trap/trappe1.png',
            'disk_return': 'assets/disk/disk_return.png',
            'disk_0': 'assets/disk/disk0.png',
            'disk_1': 'assets/disk/disk1.png',
            'disk_2': 'assets/disk/disk2.png',
            'disk_3': 'assets/disk/disk3.png',
            'disk_4': 'assets/disk/disk4.png',
            'disk_5': 'assets/disk/disk5.png',
        }

        self.THEMES = {
            'classic' : "ui/assets/bg/classic_bg.jpg",
            'spy' : "ui/assets/bg/spy_bg.jpg",
        }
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