import pygame
import math
import os

from pygame.display import update

from gameLogic.game_manager import GameManager
from .utils import load_background
from board.tile import Tile
from board.hexagonal_grid import HexGrid
from gameLogic.core.action_rules import ActionRules

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def get_path(filename):
    return os.path.join(BASE_DIR, filename)

def dist2(a, b):
    dx = a[0]-b[0]
    dy = a[1]-b[1]
    return dx*dx + dy*dy

# Affichage couleur hover
COLORS = {
    'normal':(30, 30, 30),
    'hole':(30, 30, 30),
    'special':(255, 255, 0),
    'occupied':(30, 30, 30),
}


PHASE_LABELS = {
    'PLACEMENT':("PLACEMENT", (100, 200, 255)),
    'WAIT_DISK':("PICK A DISK", (255, 200, 80)),
    'SELECT_PAWN':("SELECT PAWN", (180, 120, 255)),
    'MOVE':("MOVE PAWN", (100, 255, 150)),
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
        self.font_phase = pygame.font.Font(None, 30)
        self.font_big = pygame.font.Font(None, 90)
        self.bg_image = load_background(self.director.screen)

        config = self.director.game_config
        self.n_players = config.get("players")
        self.game_mode = config.get("mode", "classic")
        self.n_boards = config.get("boards") or 4
        self.version = config.get("version", "local")

        self.player_colors = [(220,70,70),(70,120,220),(70,200,70),(220,190,60)]
        self.dead_color = (128,128,128)
        self.player_names = [f"PLAYER {i+1}" for i in range(self.n_players)]
        self.current_player = 0

        self.back_rect = pygame.Rect(10, 8, 90, 34)

        self.grid_obj = HexGrid(1)
        level = self.grid_obj.get_level()
        self.grid_obj.initialisationComplete(level)
        self.all_tiles = get_all_tiles_flat(self.grid_obj.get_board())
        self.__gameManager = GameManager(self.grid_obj)
        self.__gameManager.init_players(self.n_players)
        # TEST: force le game over
        #self.__gameManager.set_phase("GAME_OVER")

        self.__action_rules = ActionRules(self.grid_obj.get_board())

        self.selected_tile = None

        self.IMAGES = {}
        self.load_assets(35)

        self.hex_size = 35
        self.offset_x = 0
        self.offset_y = 0
        self.bg_hex_image = None
        self.bg_hex_pos = (0, 0)
        self.last_grid_rect = None
        self.disk_rects = []

        self.show_quit_confirm = False
        self.confirm_yes_rect = pygame.Rect(0, 0, 0, 0)
        self.confirm_no_rect = pygame.Rect(0, 0, 0, 0)

        self.rotations = config.get("rotations", [0, 0, 0, 0])
        self.current_board_index = 0

        self.pass_turn_rect = pygame.Rect(0, 0, 0, 0)

    def load_assets(self, size):
        asset_files = {
            'pawn_red':'assets/pawn/pion_rouge.png',
            'pawn_yellow':'assets/pawn/pion_jaune.png',
            'pawn_blue':'assets/pawn/pion_bleu.png',
            'pawn_green':'assets/pawn/pion_vert.png',
            'hole':'assets/trap/trappe1.png',
            'disk_return':'assets/disk/disk_return.png',
            'disk_1':'assets/disk/disk1.png',
            'disk_2':'assets/disk/disk2.png',
            'disk_3':'assets/disk/disk3.png',
            'disk_4':'assets/disk/disk4.png',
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

    def rotate_coords(self, q, r, steps):
        for _ in range(steps%6):
            q, r =-r, q+r
        return q, r

    def on_board_change(self):
        self.current_board_index = min(self.current_board_index+1, self.n_boards-1)
        self.last_grid_rect = None

    def compute_grid_layout(self, grid_rect):
        cx = grid_rect.centerx
        cy = grid_rect.centery

        raw = []
        for t in self.all_tiles:
            q, r, _ = t.get_qrs()
            raw.append((math.sqrt(3)*q + math.sqrt(3)/2*r, 3/2*r))

        raw_grid_w = (max(p[0] for p in raw) - min(p[0] for p in raw)) + math.sqrt(3)*2
        raw_grid_h = (max(p[1] for p in raw) - min(p[1] for p in raw)) + 3

        fit = 0.82
        size = int(min((grid_rect.w*fit)/raw_grid_w, (grid_rect.h*fit)/raw_grid_h))
        self.hex_size = max(size, 1)

        positions_raw = []
        for t in self.all_tiles:
            q, r, _ = t.get_qrs()
            positions_raw.append((
                self.hex_size*(math.sqrt(3)*q + math.sqrt(3)/2*r),
                self.hex_size*(3/2*r)
            ))

        hex_half_w = (math.sqrt(3)/2) * self.hex_size
        hex_half_h = self.hex_size

        bbox_cx = (min(p[0] for p in positions_raw)-hex_half_w + max(p[0] for p in positions_raw)+hex_half_w) / 2
        bbox_cy = (min(p[1] for p in positions_raw)-hex_half_h + max(p[1] for p in positions_raw)+hex_half_h) / 2
        self.offset_x = cx - bbox_cx
        self.offset_y = cy - bbox_cy

        positions = [self.hex_to_pixel(t.get_qrs()[0], t.get_qrs()[1]) for t in self.all_tiles]
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]
        left = min(x_coords) - hex_half_w
        right = max(x_coords) + hex_half_w
        top = min(y_coords) - hex_half_h
        bottom = max(y_coords) + hex_half_h
        grid_w = int(right - left)
        grid_h = int(bottom - top)
        self.bg_hex_pos = (int(left), int(top))

        bg_path = get_path(self.grid_obj.get_path_plateau())
        if os.path.isfile(bg_path) and grid_w > 10 and grid_h > 10:
            original_bg = pygame.image.load(bg_path).convert_alpha()

            board_scale = 1.15
            bg_w = int(grid_w * board_scale)
            bg_h = int(grid_h * board_scale)

            self.bg_hex_image = pygame.transform.smoothscale(original_bg, (bg_w, bg_h))

            self.bg_hex_pos = (
                int(left - (bg_w - grid_w) / 2),
                int(top - (bg_h - grid_h) / 2)
            )
        else:
            self.bg_hex_image = None

        self.load_assets(self.hex_size)
        self.last_grid_rect = grid_rect.copy()

    def hex_to_pixel(self, q, r):
        steps = self.rotations[self.current_board_index]
        q, r = self.rotate_coords(q, r, steps)
        x = self.hex_size*(math.sqrt(3)*q+math.sqrt(3)/2*r)+self.offset_x
        y = self.hex_size*(3/2*r)+self.offset_y
        return x, y

    #Dessine des lignes rouges entre les centres des hexagones voisins.
    def draw_hex_edges(self, surface):
        HEX_NEIGHBORS = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]
        tile_set = {}
        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            tile_set[(q, r)] = tile

        drawn = set()
        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            pos_a = self.hex_to_pixel(q, r)
            for dq, dr in HEX_NEIGHBORS:
                nq, nr = q + dq, r + dr
                if (nq, nr) in tile_set:
                    edge = tuple(sorted(((q, r), (nq, nr))))
                    if edge not in drawn:
                        drawn.add(edge)
                        pos_b = self.hex_to_pixel(nq, nr)
                        pygame.draw.line(surface, (255, 0, 0), (int(pos_a[0]), int(pos_a[1])),
                                         (int(pos_b[0]), int(pos_b[1])), 2)

        # Points au centre de chaque hexagone
        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            pos = self.hex_to_pixel(q, r)
            pygame.draw.circle(surface, (255, 0, 0), (int(pos[0])+1, int(pos[1])), 5)

    def draw_hexagon(self, surface, color, center, opacity=120, border_color=None, border_width=2):
        size = self.hex_size
        temp = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
        points = []
        for i in range(6):
            angle_rad = math.pi/180*(60*i - 30)
            points.append((size + size*math.cos(angle_rad),
                           size + size*math.sin(angle_rad)))
        pygame.draw.polygon(temp, (*color, opacity), points)
        bc = (*border_color, 255) if border_color else (255, 255, 255, 50)
        if border_width > 0:
            pygame.draw.polygon(temp, bc, points, border_width)
        surface.blit(temp, (center[0]-size, center[1]-size))

    def draw_phase_banner(self, screen, px, py, bw):
        phase = self.__gameManager.get_phase()
        label, color = PHASE_LABELS.get(phase, (phase, (200, 200, 200)))

        box = pygame.Rect(px, py, bw, 38)
        surf = pygame.Surface((bw, 38), pygame.SRCALPHA)
        surf.fill((*color, 40))
        screen.blit(surf, (px, py))
        pygame.draw.rect(screen, color, box, 2, border_radius=6)

        phase_surf = self.font_phase.render(label, True, color)
        screen.blit(phase_surf, phase_surf.get_rect(center=box.center))

        return py + 48

    def draw_disk_panel(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=10)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=10)

        label = self.font_ui.render("DISKS", True, (120, 120, 160))
        screen.blit(label, (x + 12, y + 10))

        current_player = self.__gameManager.get_current_player()
        disks = current_player.get_disk_list()
        if not disks:
            return box

        phase = self.__gameManager.get_phase()
        mouse_pos = pygame.mouse.get_pos()
        self.disk_rects = []

        active_disk_value = self.__gameManager.get_disk_value()

        if active_disk_value is not None and phase in ("SELECT_PAWN", "MOVE", "END_TURN"):
            big_size = min(w - 40, 100)
            big_rect = pygame.Rect(x + (w - big_size) // 2, y + 35, big_size, big_size)

            glow_surf = pygame.Surface((big_size + 20, big_size + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 210, 80, 60), glow_surf.get_rect(), border_radius=14)
            screen.blit(glow_surf, (big_rect.x - 10, big_rect.y - 10))
            pygame.draw.rect(screen, (255, 210, 80), big_rect, 2, border_radius=10)

            key = f'disk_{active_disk_value}'
            if key in self.IMAGES:
                img = pygame.transform.smoothscale(self.IMAGES[key], (big_size, big_size))
                screen.blit(img, big_rect.topleft)
            else:
                pygame.draw.rect(screen, (180, 140, 60), big_rect, border_radius=10)
                val_surf = self.font_big.render(str(active_disk_value), True, (255, 255, 255))
                screen.blit(val_surf, val_surf.get_rect(center=big_rect.center))

            val_label = self.font_phase.render(f"VALUE  {active_disk_value}", True, (255, 210, 80))
            screen.blit(val_label, val_label.get_rect(centerx=x + w // 2, top=big_rect.bottom + 6))

        else:
            disk_size = min(70, (w - 40) // 3 - 10)
            padding = 10
            disks_per_row = 3
            total_row_w = disks_per_row * disk_size + (disks_per_row - 1) * padding
            start_x = x + (w - total_row_w) // 2
            disk_y_start = y + 38

            for i, disk in enumerate(disks):
                col = i % disks_per_row
                row = i // disks_per_row
                disk_x = start_x + col * (disk_size + padding)
                disk_y = disk_y_start + row * (disk_size + padding)
                rect = pygame.Rect(disk_x, disk_y, disk_size, disk_size)
                self.disk_rects.append((rect, i))

                hovered = rect.collidepoint(mouse_pos) and phase == "WAIT_DISK"
                alpha = 255 if disk.is_hidden() else 80

                if hovered:
                    glow = pygame.Surface((disk_size + 10, disk_size + 10), pygame.SRCALPHA)
                    glow.fill((255, 255, 255, 40))
                    screen.blit(glow, (disk_x - 5, disk_y - 5))
                    pygame.draw.rect(screen, (255, 255, 255),
                                     pygame.Rect(disk_x - 3, disk_y - 3, disk_size + 6, disk_size + 6), 2,
                                     border_radius=8)

                key = 'disk_return' if disk.is_hidden() else f'disk_{disk.get_value()}'
                if key in self.IMAGES:
                    img = pygame.transform.smoothscale(self.IMAGES[key], (disk_size, disk_size)).copy()
                    img.set_alpha(alpha)
                    screen.blit(img, (disk_x, disk_y))
                else:
                    color = (80, 80, 120) if disk.is_hidden() else (100, 80, 40)
                    surf = pygame.Surface((disk_size, disk_size), pygame.SRCALPHA)
                    pygame.draw.circle(surf, (*color, alpha), (disk_size // 2, disk_size // 2), disk_size // 2)
                    screen.blit(surf, (disk_x, disk_y))

        return box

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
            clicked_disk = self.handle_disk_click(mouse_pos)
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
                else:
                    self.selected_tile = None


        elif self.__gameManager.get_phase() == "MOVE":
            if tile and tile.is_occupied():
                pawn = tile.get_pawn()
                if pawn.get_player() == self.__gameManager.get_current_player().get_id():
                    self.__gameManager.reset_to_select()
                    self.selected_tile = None
                    selected = self.__gameManager.select_pawn(pawn)
                    if selected:
                        self.selected_tile = tile
                    return


            if tile:
                moved = self.__gameManager.move_pawn(tile)
                if moved:
                    self.selected_tile = None
                    self.current_player = self.__gameManager.get_current_player().get_id()
                    self.__gameManager.end_turn()


    def pass_turn(self):
        if self.__gameManager.get_phase() == "SELECT_PAWN":
            self.selected_tile = None
            self.__gameManager.next_player()
            self.current_player = self.__gameManager.get_current_player().get_id()
            self.__gameManager.set_phase("WAIT_DISK")

    def handle_disk_click(self, mouse_pos):
        current_player = self.__gameManager.get_current_player()
        disks = current_player.get_disk_list()
        for rect, i in self.disk_rects:
            if rect.collidepoint(mouse_pos):
                return disks[i]
        return None

    def get_click_tile(self, mouse_pos):
        mx, my = mouse_pos
        closest = None
        best = 10**18
        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            cx, cy = self.hex_to_pixel(q, r)
            d = dist2((mx, my), (cx, cy))
            if d < best:
                best = d
                closest = tile
        if closest and best < (self.hex_size * self.hex_size):
            return closest
        return None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.show_quit_confirm:
                if self.confirm_yes_rect.collidepoint(event.pos):
                    from .menu import main_menu_scene
                    self.director.change_scene(main_menu_scene)
                elif self.confirm_no_rect.collidepoint(event.pos):
                    self.show_quit_confirm = False
                return

            if self.back_rect.collidepoint(event.pos):
                self.show_quit_confirm = True
                return

            if hasattr(self, "pass_turn_rect") and self.pass_turn_rect.collidepoint(event.pos):
                self.pass_turn()
                return

            self.processPhase(event.pos)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.show_quit_confirm = not self.show_quit_confirm

    def update(self):
        if self.__gameManager.get_phase() == "GAME_OVER":
            self.director.game_config["winner"] = self.__gameManager.get_winner()
            from .victory_screen import victory_scene
            self.director.change_scene(victory_scene)
            return

        if self.__gameManager.get_phase() == "GRID_OVER":
            changed = self.__gameManager.change_grid()
            if changed:
                self.all_tiles = get_all_tiles_flat(self.__gameManager.get_board())
                self.last_grid_rect = None
                if self.__gameManager.get_phase() != "GAME_OVER":
                    self.__gameManager.set_phase("WAIT_DISK")

    def draw(self, screen):
        # if self.bg_image.get_size() != screen.get_size():
        #     self.bg_image = load_background(screen)

        w, h = screen.get_size()
        HEADER_H = 50
        GRID_W = int(w * 0.78)
        PANEL_W = w - GRID_W
        DARK = (20, 20, 35)
        MID = (35, 35, 55)

        header_rect = pygame.Rect(0, 0, w, HEADER_H)
        grid_rect = pygame.Rect(0, HEADER_H, GRID_W, h - HEADER_H)
        panel_rect = pygame.Rect(GRID_W, HEADER_H, PANEL_W, h - HEADER_H)

        mouse = pygame.mouse.get_pos()
        screen.blit(self.bg_image, (0, 0))

        if self.last_grid_rect != grid_rect:
            self.compute_grid_layout(grid_rect)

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

        # Affichage point et rond
        self.draw_hex_edges(screen)

        for tile in self.all_tiles:
            q, r, _ = tile.get_qrs()
            pos = self.hex_to_pixel(q, r)
            self.draw_hexagon(screen, get_tile_color(tile), pos, opacity=0, border_width=0)

        if self.selected_tile:
            q, r, _ = self.selected_tile.get_qrs()
            pos = self.hex_to_pixel(q, r)
            color = self.player_colors[self.__gameManager.get_current_player().get_id()]
            self.draw_hexagon(screen, color, pos, opacity=180, border_color=color, border_width=3)

        hovered = self.get_click_tile(mouse)
        if hovered and hovered != self.selected_tile:
            q, r, _ = hovered.get_qrs()
            pos = self.hex_to_pixel(q, r)
            self.draw_hexagon(screen, (200, 200, 255), pos, opacity=60)

        for tile in self.all_tiles:
            if tile.get_hole() and 'hole' in self.IMAGES:
                q, r, _ = tile.get_qrs()
                pos = self.hex_to_pixel(q, r)
                img = self.IMAGES['hole']
                screen.blit(img, img.get_rect(center=pos))

        PAWN_KEYS = {0:'pawn_red', 1:'pawn_blue', 2:'pawn_green', 3:'pawn_yellow'}
        for tile in self.all_tiles:
            if tile.is_occupied():
                q, r, _ = tile.get_qrs()
                pos = self.hex_to_pixel(q, r)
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

        players = self.__gameManager.get_players()

        for i in range(self.n_players):
            player = players[i]
            active = (i == self.__gameManager.get_current_player().get_id())

            if player.is_eliminated():
                player_color = self.dead_color
                text_color = (170, 170, 170)
            else:
                player_color = self.player_colors[i]
                text_color = (255, 255, 255)

            box = pygame.Rect(px, py, bw, 60)
            pygame.draw.rect(screen, (45, 32, 65) if active else (25, 25, 45), box, border_radius=8)
            pygame.draw.rect(screen, player_color, box, 2, border_radius=8)
            pygame.draw.circle(screen, player_color, (px + 16, box.centery), 6)
            screen.blit(self.font_ui.render(self.player_names[i], True, text_color), (px + 30, box.top + 8))

            if active and not player.is_eliminated():
                screen.blit(self.font_ui.render("Your turn", True, (255, 210, 50)), (px + 30, box.top + 32))
            elif player.is_eliminated():
                screen.blit(self.font_ui.render("Eliminated", True, (170, 170, 170)), (px + 30, box.top + 32))

            py += 68
        py += 8

        py = self.draw_phase_banner(screen, px, py, bw)

        self.draw_disk_panel(screen, px, py, bw, 200)
        py += 210

        self.draw_board_panel(screen, px, py, bw, 75)
        py += 85

        self.switch_player(screen, px, py, bw, 75)


        if self.show_quit_confirm:
            self.draw_quit_popup(screen)

    def box(self, screen, x, y, w, h, label):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22,22,42), box, border_radius=8)
        pygame.draw.rect(screen, (55,55,80), box, 1, border_radius=8)
        screen.blit(self.font_ui.render(label, True, (100,100,130)), (x+12, y+8))

    def draw_quit_popup(self, screen):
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
        msg = font_msg.render("You want to quit ?", True, (240, 255, 255))
        screen.blit(msg, msg.get_rect(center=(w//2, box.top+55)))

        btn_w, btn_h = 140, 48
        self.confirm_yes_rect = pygame.Rect(0, 0, btn_w, btn_h)
        self.confirm_yes_rect.center = (w//2-85, box.top+135)
        pygame.draw.rect(screen, (180, 50, 50), self.confirm_yes_rect, border_radius=8)
        yes_surf = self.font_ui.render("YES, go menu", True, (255, 255, 255))
        screen.blit(yes_surf, yes_surf.get_rect(center=self.confirm_yes_rect.center))

        self.confirm_no_rect = pygame.Rect(0, 0, btn_w, btn_h)
        self.confirm_no_rect.center = (w//2+85, box.top+135)
        pygame.draw.rect(screen, (50, 130, 50), self.confirm_no_rect, border_radius=8)
        no_surf = self.font_ui.render("NO, go back", True, (255, 255, 255))
        screen.blit(no_surf, no_surf.get_rect(center=self.confirm_no_rect.center))

    def draw_board_panel(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=8)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=8)
        level = self.grid_obj.get_level()
        max_level = self.n_boards

        title = self.font_ui.render(f"BOARD  {level}/{max_level}", True, (180, 180, 220))
        screen.blit(title, (x+12, y+10))
        bar_x = x + 12
        bar_y = y + 42
        bar_w = w - 24
        bar_h = 14
        pygame.draw.rect(screen, (40, 40, 65), pygame.Rect(bar_x, bar_y, bar_w, bar_h), border_radius=6)
        fill_w = int(bar_w *(level/max_level))
        pygame.draw.rect(screen, (100, 180, 255), pygame.Rect(bar_x, bar_y, fill_w, bar_h), border_radius=6)

        for i in range(1, max_level + 1):
            dot_x = bar_x + int(bar_w*(i/max_level))
            color = (100, 180, 255) if i <= level else (60, 60, 90)
            pygame.draw.circle(screen, color, (dot_x, bar_y+bar_h//2), 5)

    def switch_player(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=8)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=8)

        title = self.font_ui.render("Switch Player", True, (180, 180, 220))
        screen.blit(title, (x + 12, y + 8))

        self.pass_turn_rect = pygame.Rect(x + 12, y + 38, w - 24, 26)
        pygame.draw.rect(screen, (100, 180, 255), self.pass_turn_rect, border_radius=6)

        text = self.font_ui.render("PASS TURN", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=self.pass_turn_rect.center))
