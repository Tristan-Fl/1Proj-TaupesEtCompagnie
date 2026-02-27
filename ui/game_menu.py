import pygame
import math
import os

from gameLogic.game_manager import GameManager
from .utils import load_background
from board.tile import Tile
from board.hexagonal_grid import HexGrid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_path(filename):
    return os.path.join(BASE_DIR, filename)

def dist2(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    return dx*dx + dy*dy

COLORS = {
    'normal':  (30, 30, 30),
    'hole':    (30, 30, 30),
    'special': (255, 255, 0),
    'occupied':(30, 30, 30),
}

def scale_contain(surface, max_w, max_h):
    w, h = surface.get_size()
    if w == 0 or h == 0:
        return surface
    ratio = min(max_w / w, max_h / h)
    new_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
    return pygame.transform.smoothscale(surface, new_size)

def get_tile_color(tile):
    if tile.get_hole():
        return COLORS['hole']
    elif tile.get_special():
        return COLORS['special']
    elif tile.is_occupied():
        return COLORS['occupied']
    else:
        return COLORS['normal']

def get_all_tiles_flat(board):
    tiles = []
    for row in board:
        for tile in row:
            if isinstance(tile, Tile):
                tiles.append(tile)
    return tiles


class game_scene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 36)
        self.font_ui = pygame.font.Font(None, 28)
        self.font_big = pygame.font.Font(None, 90)
        self.bg_image = load_background(self.director.screen)

        config = self.director.game_config
        self.n_players = config.get("players")
        self.game_mode = config.get("mode", "classic")
        self.n_boards = config.get("boards")
        self.version = config.get("version", "local")

        self.player_colors = [(220,70,70), (70,120,220), (70,200,70), (220,190,60)]
        self.player_names = [f"PLAYER {i+1}" for i in range(self.n_players)]
        self.current_player = 0

        self.back_rect = pygame.Rect(10, 8, 90, 34)

        self.grid_obj = HexGrid(1)
        level = self.grid_obj.get_level()
        self.grid_obj.initialisationComplete(level)
        board = self.grid_obj.get_board()
        self.all_tiles = get_all_tiles_flat(board)
        self.__gameManager = GameManager(board)
        self.__gameManager.init_players(self.n_players)
        self.__diskValue = None

        self.selected_tile = None

        self.IMAGES = {}
        self._load_assets(35)

        self.hex_size = 35
        self.offset_x = 0
        self.offset_y = 0
        self.bg_hex_image = None
        self.bg_hex_pos = (0, 0)
        self._last_grid_rect = None

        self._show_quit_confirm = False
        # Init rects popup (évite AttributeError si clic avant premier draw)
        self._confirm_yes_rect = pygame.Rect(0, 0, 0, 0)
        self._confirm_no_rect = pygame.Rect(0, 0, 0, 0)

    def _load_assets(self, size):
        asset_files = {
            'pawn_red': 'assets/pawn/pion_rouge.png',
            'pawn_yellow': 'assets/pawn/pion_jaune.png',
            'pawn_blue': 'assets/pawn/pion_bleu.png',
            'pawn_green': 'assets/pawn/pion_vert.png',
            'hole': 'assets/trap/trappe1.png',
            'disk_return': 'assets/disk/disk_return.png',
            'disk_1': 'assets/disk/disk1.png',
            'disk_2': 'assets/disk/disk2.png',
            'disk_3': 'assets/disk/disk3.png',
            'disk_4': 'assets/disk/disk4.png'
        }
        for key, filename in asset_files.items():
            path = get_path(filename)
            if os.path.isfile(path):
                try:
                    img = pygame.image.load(path).convert_alpha()
                    if key == 'hole':
                        d_in = math.sqrt(3) * size
                        max_side = int(d_in / math.sqrt(2) * 0.98)
                        img = scale_contain(img, max_side, max_side)
                    else:
                        d_in = math.sqrt(3) * size
                        max_side = int(d_in / math.sqrt(2) * 1.20)
                        img = scale_contain(img, max_side, max_side)
                    self.IMAGES[key] = img
                except pygame.error:
                    print(f"Erreur chargement : {filename}")

    def _compute_grid_layout(self, grid_rect):
        cx = grid_rect.centerx
        cy = grid_rect.centery

        raw = []
        for t in self.all_tiles:
            q, r, _ = t.get_qrs()
            x = math.sqrt(3) * q + math.sqrt(3) / 2 * r
            y = 3 / 2 * r
            raw.append((x, y))

        raw_min_x = min(p[0] for p in raw)
        raw_max_x = max(p[0] for p in raw)
        raw_min_y = min(p[1] for p in raw)
        raw_max_y = max(p[1] for p in raw)

        raw_grid_w = (raw_max_x - raw_min_x) + math.sqrt(3) * 2
        raw_grid_h = (raw_max_y - raw_min_y) + 3

        fit = 0.82
        size = int(min(
            (grid_rect.w * fit) / raw_grid_w,
            (grid_rect.h * fit) / raw_grid_h
        ))
        self.hex_size = max(size, 1)

        positions_raw = []
        for t in self.all_tiles:
            q, r, _ = t.get_qrs()
            x = self.hex_size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r)
            y = self.hex_size * (3 / 2 * r)
            positions_raw.append((x, y))

        hex_half_w = (math.sqrt(3) / 2) * self.hex_size
        hex_half_h = self.hex_size

        left_raw = min(p[0] for p in positions_raw) - hex_half_w
        right_raw = max(p[0] for p in positions_raw) + hex_half_w
        top_raw = min(p[1] for p in positions_raw) - hex_half_h
        bottom_raw = max(p[1] for p in positions_raw) + hex_half_h

        # Centre du bounding box
        bbox_cx = (left_raw + right_raw) / 2
        bbox_cy = (top_raw + bottom_raw) / 2

        self.offset_x = cx - bbox_cx
        self.offset_y = cy - bbox_cy

        positions = [self._hex_to_pixel(t.get_qrs()[0], t.get_qrs()[1]) for t in self.all_tiles]
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]

        left = min(x_coords) - hex_half_w
        right = max(x_coords) + hex_half_w
        top = min(y_coords) - hex_half_h
        bottom = max(y_coords) + hex_half_h

        grid_w = int(right - left)
        grid_h = int(bottom - top)
        self.bg_hex_pos = (int(left), int(top))

        bg_path = get_path('assets/plateau/plateau 1.png')
        if os.path.isfile(bg_path) and grid_w > 10 and grid_h > 10:
            original_bg = pygame.image.load(bg_path).convert_alpha()
            self.bg_hex_image = pygame.transform.smoothscale(original_bg, (grid_w, grid_h))
        else:
            self.bg_hex_image = None

        self._load_assets(self.hex_size)
        self._last_grid_rect = grid_rect.copy()

    def processPhase(self, mouse_pos):
        tile = self.get_click_tile(mouse_pos)
        if self.__gameManager.get_phase() == "PLACEMENT":
            if tile:
                placed = self.__gameManager.place_pawn(tile)
                if not placed:
                    self.selected_tile = tile
                else:
                    self.selected_tile = None
                    self.current_player = self.__gameManager.get_current_player().get_id()


        elif self.__gameManager.get_phase() == "WAIT_DISK":
            clicked_disk = self._handle_disk_click(mouse_pos)
            if clicked_disk and clicked_disk.is_hidden():
                player = self.__gameManager.get_current_player()
                disks = player.get_disk_list()
                index = None
                for i in range(len(disks)):
                    if disks[i] == clicked_disk:
                        index = i
                value = self.__gameManager.pick_disk(index)
                if value is not None:
                    self.current_player = self.__gameManager.get_current_player().get_id()


        elif self.__gameManager.get_phase() == "SELECT_PAWN":
            if tile and tile.is_occupied():
                pawn = tile.get_pawn()
                selected = self.__gameManager.select_pawn(pawn)
                if selected:
                    self.selected_tile = tile

        elif self.__gameManager.get_phase() == "MOVE":
            if tile:
                moved = self.__gameManager.move_pawn(tile)
                if moved:
                    self.selected_tile = None
                    # après le move, end_turn automatiquement
                    self.__gameManager.end_turn()
                    self.current_player = self.__gameManager.get_current_player().get_id()



    def _handle_disk_click(self, mouse_pos):
        current_player = self.__gameManager.get_current_player()
        disks = current_player.get_disk_list()

        for rect, i in self._disk_rects:
            if rect.collidepoint(mouse_pos):
                return disks[i]

        return None

    def _hex_to_pixel(self, q, r):
        x = self.hex_size * (math.sqrt(3) * q + math.sqrt(3) / 2 * r) + self.offset_x
        y = self.hex_size * (3 / 2 * r) + self.offset_y
        return x, y

    def _draw_hexagon(self, surface, color, center, opacity=120):
        size = self.hex_size
        temp = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        points = []
        for i in range(6):
            angle_rad = math.pi / 180 * (60 * i - 30)
            points.append((size + size * math.cos(angle_rad),
                           size + size * math.sin(angle_rad)))
        pygame.draw.polygon(temp, (*color, opacity), points)
        pygame.draw.polygon(temp, (255, 255, 255, 50), points, 1)
        surface.blit(temp, (center[0] - size, center[1] - size))

    def _draw_disk_panel(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=8)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=8)

        label = self.font_ui.render("Disques", True, (100, 100, 130))
        screen.blit(label, (x + 12, y + 8))

        current_player = self.__gameManager.get_current_player()
        disks = current_player.get_disk_list()

        if not disks:
            return

        disk_size = 70
        padding = 6
        disks_per_row = 3
        start_x = x + (w - (disks_per_row * (disk_size + padding) - padding)) // 2
        disk_y_start = y + 45

        self._disk_rects = []  # reset

        for i, disk in enumerate(disks):
            col = i % disks_per_row
            row = i // disks_per_row
            disk_x = start_x + col * (disk_size + padding)
            disk_y = disk_y_start + row * (disk_size + padding)

            self._disk_rects.append((pygame.Rect(disk_x, disk_y, disk_size, disk_size), i))

            cx = disk_x + disk_size // 2
            cy = disk_y + disk_size // 2

            if disk.is_hidden():
                key = 'disk_return'
            else:
                key = f'disk_{disk.get_value()}'

            if key in self.IMAGES:
                img = pygame.transform.smoothscale(self.IMAGES[key], (disk_size, disk_size))
                screen.blit(img, (disk_x, disk_y))
            else:
                color = (80, 80, 120) if disk.is_hidden() else (180, 140, 60)
                pygame.draw.circle(screen, color, (cx, cy), disk_size // 2)
                if not disk.is_hidden():
                    val_surf = self.font_ui.render(str(disk.get_value()), True, (255, 255, 255))
                    screen.blit(val_surf, val_surf.get_rect(center=(cx, cy)))

        return box

    def get_click_tile(self, mouse_pos):
        mx, my = mouse_pos
        closest = None
        best = 10**18
        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            cx, cy = self._hex_to_pixel(q, r)
            d = dist2((mx, my), (cx, cy))
            if d < best:
                best = d
                closest = tile
        if closest and best < (self.hex_size * self.hex_size):
            return closest
        return None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._show_quit_confirm:
                if self._confirm_yes_rect.collidepoint(event.pos):
                    from .menu import main_menu_scene
                    self.director.change_scene(main_menu_scene)
                elif self._confirm_no_rect.collidepoint(event.pos):
                    self._show_quit_confirm = False
                return
            else:
                if self.back_rect.collidepoint(event.pos):
                    self._show_quit_confirm = True
            self.processPhase(event.pos)


        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self._show_quit_confirm = not self._show_quit_confirm
            if event.key == pygame.K_SPACE and not self._show_quit_confirm:
                self.current_player = (self.current_player + 1) % self.n_players

    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = load_background(screen)

        w, h = screen.get_size()
        HEADER_H = 50
        GRID_W = int(w * 0.78)
        PANEL_W = w - GRID_W
        DARK = (20, 20, 35)
        MID = (35, 35, 55)

        header_rect = pygame.Rect(0, 0, w, HEADER_H)
        grid_rect   = pygame.Rect(0, HEADER_H, GRID_W, h - HEADER_H)
        panel_rect  = pygame.Rect(GRID_W, HEADER_H, PANEL_W, h - HEADER_H)

        mouse = pygame.mouse.get_pos()
        screen.blit(self.bg_image, (0, 0))

        if self._last_grid_rect != grid_rect:
            self._compute_grid_layout(grid_rect)

        pygame.draw.rect(screen, DARK, header_rect)
        col = (255,255,255) if self.back_rect.collidepoint(mouse) else (140,140,160)
        pygame.draw.rect(screen, MID, self.back_rect, border_radius=6)
        pygame.draw.rect(screen, col, self.back_rect, 2, border_radius=6)
        quit_surf = self.font_ui.render("QUIT", True, col)
        screen.blit(quit_surf, quit_surf.get_rect(center=self.back_rect.center))
        title_surf = self.font_title.render("TAUPES ET COMPAGNIES", True, (240,255,255))
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, HEADER_H // 2)))

        pygame.draw.rect(screen, DARK, grid_rect)

        screen.set_clip(grid_rect)

        if self.bg_hex_image:
            screen.blit(self.bg_hex_image, self.bg_hex_pos)

        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            pos = self._hex_to_pixel(q, r)
            self._draw_hexagon(screen, get_tile_color(tile), pos, opacity=0)

        for tile in self.all_tiles:
            if tile.get_hole() and 'hole' in self.IMAGES:
                q, r, _ = tile.get_qrs()
                pos = self._hex_to_pixel(q, r)
                img = self.IMAGES['hole']
                screen.blit(img, img.get_rect(center=pos))

        PAWN_KEYS = {0: 'pawn_red', 1: 'pawn_blue', 2: 'pawn_green', 3: 'pawn_yellow'}

        for tile in self.all_tiles:
            if tile.is_occupied():
                q, r, _ = tile.get_qrs()
                pos = self._hex_to_pixel(q, r)
                pawn = tile.get_pawn()
                pawn_key = PAWN_KEYS.get(pawn.get_player(), 'pawn_red')
                if pawn_key in self.IMAGES:
                    img = self.IMAGES[pawn_key]
                    screen.blit(img, img.get_rect(center=pos))

        screen.set_clip(None)

        pygame.draw.rect(screen, (15,15,28), panel_rect)
        pygame.draw.rect(screen, (40,40,65), panel_rect, 1)

        px = GRID_W + 12
        py = HEADER_H + 16
        bw = PANEL_W - 24

        for i in range(self.n_players):
            active = (i == self.current_player)
            box = pygame.Rect(px, py, bw, 60)
            pygame.draw.rect(screen, (45,32,65) if active else (25,25,45), box, border_radius=8)
            pygame.draw.rect(screen, self.player_colors[i], box, 2, border_radius=8)
            pygame.draw.circle(screen, self.player_colors[i], (px+16, box.centery), 6)
            screen.blit(self.font_ui.render(self.player_names[i], True, (255,255,255)), (px+30, box.top+8))
            if active:
                screen.blit(self.font_ui.render("your turn", True, (255,210,50)), (px+30, box.top+32))
            py += 68
        py += 12

        self._draw_disk_panel(screen, px, py, bw, 200)
        py += 210
        self._box(screen, px, py, bw, 75, "placeholder board actif")

        # Popup confirmation quitter (par-dessus tout)
        if self._show_quit_confirm:
            self._draw_quit_popup(screen)

    def _box(self, screen, x, y, w, h, label):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22,22,42), box, border_radius=8)
        pygame.draw.rect(screen, (55,55,80), box, 1, border_radius=8)
        screen.blit(self.font_ui.render(label, True, (100,100,130)), (x+12, y+8))

    def _draw_quit_popup(self, screen):
        w, h = screen.get_size()

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        box_w, box_h = 420, 200
        box = pygame.Rect(0, 0, box_w, box_h)
        box.center = (w//2, h//2)
        pygame.draw.rect(screen, (20, 20, 38), box, border_radius=14)
        pygame.draw.rect(screen, (80, 80, 140), box, 2, border_radius=14)

        font_msg = pygame.font.Font(None, 38)
        msg = font_msg.render("Quit to menu ?", True, (240, 255, 255))
        screen.blit(msg, msg.get_rect(center=(w//2, box.top+55)))

        btn_w, btn_h = 140, 48
        self._confirm_yes_rect = pygame.Rect(0, 0, btn_w, btn_h)
        self._confirm_yes_rect.center = (w//2-85, box.top+135)
        pygame.draw.rect(screen, (180, 50, 50), self._confirm_yes_rect, border_radius=8)
        yes_surf = self.font_ui.render("YES", True, (255, 255, 255))
        screen.blit(yes_surf, yes_surf.get_rect(center=self._confirm_yes_rect.center))

        self._confirm_no_rect = pygame.Rect(0, 0, btn_w, btn_h)
        self._confirm_no_rect.center = (w//2+85, box.top+135)
        pygame.draw.rect(screen, (50, 130, 50), self._confirm_no_rect, border_radius=8)
        no_surf = self.font_ui.render("NO", True, (255, 255, 255))
        screen.blit(no_surf, no_surf.get_rect(center=self._confirm_no_rect.center))