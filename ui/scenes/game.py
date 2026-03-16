import math

from gameLogic.game_manager import GameManager
from ui.utils import *
from ui.variable_ui import UIConfig
from board.hexagonal_grid import HexGrid

class GameScene:
    def __init__(self, director):
        # Référence vers le directeur de scène
        self.__director = director
        # Polices utilisées dans l'interface
        self.__font_title = pygame.font.Font(None, 36)
        self.__font_ui = pygame.font.Font(None, 28)
        self.__font_phase = pygame.font.Font(None, 30)
        self.__font_big = pygame.font.Font(None, 90)

        # Fond de la scène
        self.__bg_image = load_background(self.__director.get_screen())

        # Configuration de la partie récupérée depuis le director
        self.__config = self.__director.game_config
        self.__n_players = self.__config.get("players")
        self.__game_mode = self.__config.get("mode", "classic")
        self.__n_boards = self.__config.get("boards") or 4
        self.__version = self.__config.get("__version", "local")

        # Noms affichés dans le panneau de droite
        self.__player_names = [f"PLAYER {i+1}" for i in range(self.__n_players)]

        # Bouton retour / quitter
        self.__back_rect = pygame.Rect(10, 8, 90, 34)

        # Initialisation de la grille et du moteur de jeu
        self.__grid_obj = HexGrid(1)
        self.__level = self.__grid_obj.get_level()
        self.__grid_obj.initialisationComplete(self.__level)
        self.__all_tiles = self.__grid_obj.get_all_tiles_flat()
        self.__gameManager = GameManager(self.__grid_obj)
        self.__gameManager.init_players(self.__n_players)

        # Style par defaut menu
        self.__ui_config = UIConfig()
        self.__ZOOM_TARGET = self.__ui_config.welcome_zoom  # Zoom fixe pour cette scène

        # Chargement des images du jeu
        self.__IMAGES = {}
        self.load_assets(35)

        # Variables de calcul et d'affichage de la grille
        self.__hex_size = 35
        self.__offset_x = 0
        self.__offset_y = 0
        self.__bg_hex_image = None
        self.__hex_sizebg_hex_pos = (0, 0)
        self.__last_grid_rect = None
        self.__disk_rects = []

        # Fenêtre de confirmation pour quitter
        self.__show_quit_confirm = False
        self.__confirm_yes_rect = pygame.Rect(0, 0, 0, 0)
        self.__confirm_no_rect = pygame.Rect(0, 0, 0, 0)

        # Rotation des plateaux et index du plateau actuel
        self.__rotations = self.__config.get("rotations", [0, 0, 0, 0])
        self.__current_board_index = 0

        # Bouton pour passer le tour
        self.__pass_turn_rect = pygame.Rect(0, 0, 0, 0)

    def get_zoom_target(self):
        return self.__ZOOM_TARGET

    # Chargement/mise en forme des images du jeu
    def load_assets(self, size):
        for key, filename in self.__ui_config.asset_files.items():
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
                    self.__IMAGES[key] = img
                except pygame.error:
                    print(f"Erreur chargement : {filename}")

    # Rotation hexagonal pour choix d'orientation
    def rotate_coords(self, q, r, steps):
        for _ in range(steps%6):
            q, r =-r, q+r
        return q, r

    # Passe au plateau suivant
    def on_board_change(self):
        self.__current_board_index = min(self.__current_board_index+1, self.__n_boards-1)
        self.__last_grid_rect = None

    # Calcule toute la géométrie d'affichage de la grille
    def compute_grid_layout(self, grid_rect):
        # Centre de la zone où la grille doit être affichée
        cx = grid_rect.centerx
        cy = grid_rect.centery

        # Coordonnées (q,r,s)
        raw = []
        for t in self.__all_tiles:
            q, r, _ = t.get_qrs()
            raw.append((math.sqrt(3)*q + math.sqrt(3)/2*r, 3/2*r))

        # Hauteur et largeur de la grille
        raw_grid_w = (max(p[0] for p in raw) - min(p[0] for p in raw)) + math.sqrt(3)*2
        raw_grid_h = (max(p[1] for p in raw) - min(p[1] for p in raw)) + 3

        # Calcule la taille maximale d'un hexagone
        fit = 0.82
        size = int(min((grid_rect.w*fit)/raw_grid_w, (grid_rect.h*fit)/raw_grid_h))
        self.__hex_size = max(size, 1)

        # Recalcule les positions avec la vraie taille des hexagones
        positions_raw = []
        for t in self.__all_tiles:
            q, r, _ = t.get_qrs()
            positions_raw.append((self.__hex_size*(math.sqrt(3)*q + math.sqrt(3)/2*r), self.__hex_size*(3/2*r)))

        # Milieu d'un hexagone
        hex_half_w = (math.sqrt(3)/2) * self.__hex_size
        hex_half_h = self.__hex_size

        # Centrer la grille
        bbox_cx = (min(p[0] for p in positions_raw)-hex_half_w + max(p[0] for p in positions_raw)+hex_half_w) / 2
        bbox_cy = (min(p[1] for p in positions_raw)-hex_half_h + max(p[1] for p in positions_raw)+hex_half_h) / 2
        self.__offset_x = cx - bbox_cx
        self.__offset_y = cy - bbox_cy

        # Convertit toutes les cases en positions
        positions = [self.hex_to_pixel(t.get_qrs()[0], t.get_qrs()[1]) for t in self.__all_tiles]
        x_coords = [p[0] for p in positions]
        y_coords = [p[1] for p in positions]

        # Calcule les bords
        left = min(x_coords) - hex_half_w
        right = max(x_coords) + hex_half_w
        top = min(y_coords) - hex_half_h
        bottom = max(y_coords) + hex_half_h
        grid_w = int(right - left)
        grid_h = int(bottom - top)

        # Image de fond
        self.__hex_sizebg_hex_pos = (int(left), int(top))
        bg_path = get_path(self.__grid_obj.get_path_plateau())
        if os.path.isfile(bg_path) and grid_w > 10 and grid_h > 10:
            original_bg = pygame.image.load(bg_path).convert_alpha()

            board_scale = 1.15
            bg_w = int(grid_w * board_scale)
            bg_h = int(grid_h * board_scale)

            self.__bg_hex_image = pygame.transform.smoothscale(original_bg, (bg_w, bg_h))

            self.__hex_sizebg_hex_pos = (int(left - (bg_w - grid_w) / 2), int(top - (bg_h - grid_h) / 2))
        else:
            self.__bg_hex_image = None

        self.load_assets(self.__hex_size)
        self.__last_grid_rect = grid_rect.copy()

    # Convertit des coordonnées (q, r) en pixel (x, y)
    def hex_to_pixel(self, q, r):
        steps = self.__rotations[self.__current_board_index]
        q, r = self.rotate_coords(q, r, steps)
        x = self.__hex_size*(math.sqrt(3)*q+math.sqrt(3)/2*r)+self.__offset_x
        y = self.__hex_size*(3/2*r)+self.__offset_y
        return x, y

    #Dessine les lignes pointillées
    def draw_dashed_line(self, surface, start_pos, end_pos):
        x1, y1 = start_pos[0], start_pos[1]
        x2, y2 = end_pos[0], end_pos[1]
        dx = x2 - x1
        dy = y2 - y1
        length = (dx * dx + dy * dy) ** 0.5
        dx = dx / length
        dy = dy / length
        step = 12
        for i in range(6):
            start = i * step
            end = start + 8
            dash_x1 = x1 + dx * start
            dash_y1 = y1 + dy * start
            dash_x2 = x1 + dx * min(end, length)
            dash_y2 = y1 + dy * min(end, length)
            if (dash_x2 - dash_x1) ** 2 + (dash_y2 - dash_y1) ** 2 :
                pygame.draw.line(surface,(255, 0, 0),
                                 (int(dash_x1), int(dash_y1)),
                                 (int(dash_x2), int(dash_y2)), 2)

    # Dessine des lignes entre les centres des hexagones voisins
    def draw_hex_edges(self, surface):
        center_qr = (0, 0)
        tile_set = {}
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            tile_set[(q, r)] = tile
        drawn = set()
        hex_neighbors = [(1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)]

        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pos_a = self.hex_to_pixel(q, r)

            for dq, dr in hex_neighbors:
                nq, nr = q + dq, r + dr
                if (nq, nr) in tile_set:
                    edge = tuple(sorted(((q, r), (nq, nr))))
                    if edge not in drawn:
                        drawn.add(edge)
                        pos_b = self.hex_to_pixel(nq, nr)

                        if ((tile.is_restricted() and (nq, nr) == center_qr) or
                            ((q, r) == center_qr and tile_set[(nq, nr)].is_restricted())) and self.__n_players == 2:
                            self.draw_dashed_line(surface, (int(pos_a[0]), int(pos_a[1])),
                                                  (int(pos_b[0]), int(pos_b[1])))
                        else:
                            pygame.draw.line(surface, (255, 0, 0), (int(pos_a[0]), int(pos_a[1])),
                                             (int(pos_b[0]), int(pos_b[1])), 2)

        # Points au centre de chaque hexagone
        for tile in self.__all_tiles:
            size = 5
            if tile.get_special():
                size = 10
            q, r, _ = tile.get_qrs()
            pos = self.hex_to_pixel(q, r)
            pygame.draw.circle(surface, (255, 0, 0), (int(pos[0]) + 1, int(pos[1])), size)

    def draw_hexagon(self, surface, color, center, opacity=120, border_color=None, border_width=2):
        size = self.__hex_size
        temp = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
        points = []
        for i in range(6):
            angle_rad = math.pi/180*(60*i - 30)
            points.append((size + size*math.cos(angle_rad), size + size*math.sin(angle_rad)))
        pygame.draw.polygon(temp, (*color, opacity), points)
        bc = (*border_color, 255) if border_color else (255, 255, 255, 50)
        if border_width > 0:
            pygame.draw.polygon(temp, bc, points, border_width)
        surface.blit(temp, (center[0]-size, center[1]-size))

    # Affiche la phase actuelle du jeu dans un bandeau coloré
    def draw_phase_banner(self, screen, px, py, bw):
        phase = self.__gameManager.get_phase()
        label, color = self.__ui_config.PHASE_LABELS.get(phase, (phase, (200, 200, 200)))

        box = pygame.Rect(px, py, bw, 38)
        surf = pygame.Surface((bw, 38), pygame.SRCALPHA)
        surf.fill((*color, 40))
        screen.blit(surf, (px, py))
        pygame.draw.rect(screen, color, box, 2, border_radius=6)

        phase_surf = self.__font_phase.render(label, True, color)
        screen.blit(phase_surf, phase_surf.get_rect(center=box.center))

        return py + 48

    # Affichage des disques
    def draw_disk_panel(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=10)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=10)

        label = self.__font_ui.render("DISKS", True, (120, 120, 160))
        screen.blit(label, (x + 12, y + 10))

        current_player = self.__gameManager.get_current_player()
        disks = current_player.get_disk_list()
        if not disks:
            return box

        phase = self.__gameManager.get_phase()
        mouse_pos = pygame.mouse.get_pos()
        self.__disk_rects = []

        active_disk_value = self.__gameManager.get_disk_value()

        if active_disk_value is not None and phase in ("SELECT_PAWN", "MOVE", "END_TURN"):
            big_size = min(w - 40, 100)
            big_rect = pygame.Rect(x + (w - big_size) // 2, y + 35, big_size, big_size)

            glow_surf = pygame.Surface((big_size + 20, big_size + 20), pygame.SRCALPHA)
            pygame.draw.rect(glow_surf, (255, 210, 80, 60), glow_surf.get_rect(), border_radius=14)
            screen.blit(glow_surf, (big_rect.x - 10, big_rect.y - 10))
            pygame.draw.rect(screen, (255, 210, 80), big_rect, 2, border_radius=10)

            key = f'disk_{active_disk_value}'
            if key in self.__IMAGES:
                img = pygame.transform.smoothscale(self.__IMAGES[key], (big_size, big_size))
                screen.blit(img, big_rect.topleft)
            else:
                pygame.draw.rect(screen, (180, 140, 60), big_rect, border_radius=10)
                val_surf = self.__font_big.render(str(active_disk_value), True, (255, 255, 255))
                screen.blit(val_surf, val_surf.get_rect(center=big_rect.center))

            val_label = self.__font_phase.render(f"VALUE  {active_disk_value}", True, (255, 210, 80))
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
                self.__disk_rects.append((rect, i))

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
                if key in self.__IMAGES:
                    img = pygame.transform.smoothscale(self.__IMAGES[key], (disk_size, disk_size)).copy()
                    img.set_alpha(alpha)
                    screen.blit(img, (disk_x, disk_y))
                else:
                    color = (80, 80, 120) if disk.is_hidden() else (100, 80, 40)
                    surf = pygame.Surface((disk_size, disk_size), pygame.SRCALPHA)
                    pygame.draw.circle(surf, (*color, alpha), (disk_size // 2, disk_size // 2), disk_size // 2)
                    screen.blit(surf, (disk_x, disk_y))

        return box

    # Gère l'action du clic en fonction de la phase
    def process_phase(self, mouse_pos):
        tile = self.get_click_tile(mouse_pos)

        # Phase de placement initial des pions
        if self.__gameManager.get_phase() == "PLACEMENT":
            if tile:
                placed = self.__gameManager.place_pawn(tile)
                if not placed:
                    self.__gameManager.set_selected_tile(tile)
                else:
                    self.__gameManager.set_selected_tile(None)

        # Phase d'attente du choix d'un disque
        elif self.__gameManager.get_phase() == "WAIT_DISK":
            clicked_disk = self.handle_disk_click(mouse_pos)
            if clicked_disk and clicked_disk.is_hidden():
                player = self.__gameManager.get_current_player()
                disks = player.get_disk_list()
                index = None
                for i in range(len(disks)):
                    if disks[i] == clicked_disk:
                        index = i
                self.__gameManager.pick_disk(index)

        # Phase de sélection d'un pion à déplacer
        elif self.__gameManager.get_phase() == "SELECT_PAWN":
            if tile and tile.is_occupied():
                pawn = tile.get_pawn()
                selected = self.__gameManager.select_pawn(pawn)
                if selected:
                    self.__gameManager.set_selected_tile(tile)
                else:
                    self.__gameManager.set_selected_tile(None)

        # Phase de déplacement du pion sélectionné
        elif self.__gameManager.get_phase() == "MOVE":
            if tile and tile.is_occupied():
                pawn = tile.get_pawn()
                if pawn.get_player() == self.__gameManager.get_current_player().get_id():
                    self.__gameManager.reset_to_select()
                    self.__gameManager.set_selected_tile(None)
                    selected = self.__gameManager.select_pawn(pawn)
                    if selected:
                        self.__gameManager.set_selected_tile(tile)
                    return

            if tile:
                moved = self.__gameManager.move_pawn(tile)
                if moved:
                    if not self.__gameManager.check_special_case(tile):
                        self.__gameManager.set_selected_tile(None)
                        self.__gameManager.end_turn()

    # Retourne le disque cliqué par le joueur
    def handle_disk_click(self, mouse_pos):
        current_player = self.__gameManager.get_current_player()
        disks = current_player.get_disk_list()
        for rect, i in self.__disk_rects:
            if rect.collidepoint(mouse_pos):
                return disks[i]
        return None

    # Recherche la case la plus proche de la souris
    def get_click_tile(self, mouse_pos):
        mx, my = mouse_pos
        closest = None
        best = 10**18
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            cx, cy = self.hex_to_pixel(q, r)
            d = dist2((mx, my), (cx, cy))
            if d < best:
                best = d
                closest = tile
        if closest and best < (self.__hex_size * self.__hex_size):
            return closest
        return None

    # Gère les entrées utilisateur
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__show_quit_confirm:
                if self.__confirm_yes_rect.collidepoint(event.pos):
                    self.__director.change_scene("main")
                elif self.__confirm_no_rect.collidepoint(event.pos):
                    self.__show_quit_confirm = False
                return

            # Ouvre la confirmation de sortie
            if self.__back_rect.collidepoint(event.pos):
                self.__show_quit_confirm = True
                return

            # Permet de passer manuellement au joueur suivant
            if self.__pass_turn_rect.collidepoint(event.pos):
                self.__gameManager.pass_turn()
                return

            self.process_phase(event.pos)

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.__show_quit_confirm = not self.__show_quit_confirm

    # Met à jour l'état global de la scène
    def update(self):
        if self.__gameManager.get_phase() == "GAME_OVER":
            self.__director.game_config["winner"] = self.__gameManager.get_winner()
            self.__director.game_config["final_tiles"] = self.__all_tiles
            self.__director.game_config["final_rotations"] = self.__rotations
            self.__director.game_config["final_board"] = self.__current_board_index
            self.__director.change_scene("victory")
            return

        if self.__gameManager.get_phase() == "GRID_OVER":
            changed = self.__gameManager.change_grid()
            if changed:
                self.__all_tiles = self.__grid_obj.get_all_tiles_flat()
                self.__last_grid_rect = None
                if self.__gameManager.get_phase() != "GAME_OVER":
                    self.__gameManager.set_phase("WAIT_DISK")

    # Dessine toute la scène
    def draw(self, screen):

        w, h = screen.get_size()
        header_h = 50
        grid = int(w * 0.78)
        panel = w - grid
        dark = (20, 20, 35)
        mid = (35, 35, 55)

        # Découpage de l'écran en trois zones
        header_rect = pygame.Rect(0, 0, w, header_h)
        grid_rect = pygame.Rect(0, header_h, grid, h - header_h)
        panel_rect = pygame.Rect(grid, header_h, panel, h - header_h)

        mouse = pygame.mouse.get_pos()
        screen.blit(self.__bg_image, (0, 0))

        # Recalcule la géométrie de la grille si la zone a changé
        if self.__last_grid_rect != grid_rect:
            self.compute_grid_layout(grid_rect)

        # Dessin de l'en-tête avec le bouton quitter et le titre
        pygame.draw.rect(screen, dark, header_rect)
        col = (255,255,255) if self.__back_rect.collidepoint(mouse) else (140,140,160)
        pygame.draw.rect(screen, mid, self.__back_rect, border_radius=6)
        pygame.draw.rect(screen, col, self.__back_rect, 2, border_radius=6)
        quit_surf = self.__font_ui.render("QUIT", True, col)
        screen.blit(quit_surf, quit_surf.get_rect(center=self.__back_rect.center))
        title_surf = self.__font_title.render("TAUPES ET COMPAGNIES", True, (240,255,255))
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, header_h // 2)))

        pygame.draw.rect(screen, dark, grid_rect)
        screen.set_clip(grid_rect)

        if self.__bg_hex_image:
            screen.blit(self.__bg_hex_image, self.__hex_sizebg_hex_pos)

        # Affichage lignes
        self.draw_hex_edges(screen)

        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pos = self.hex_to_pixel(q, r)
            self.draw_hexagon(screen, self.__ui_config.get_tile_color(tile), pos, opacity=0, border_width=0)

        if self.__gameManager.get_selected_tile():
            q, r, _ = self.__gameManager.get_selected_tile().get_qrs()
            pos = self.hex_to_pixel(q, r)
            color = self.__ui_config.player_colors[self.__gameManager.get_current_player().get_id()]
            self.draw_hexagon(screen, color, pos, opacity=180, border_color=color, border_width=3)

        # Met en surbrillance la case sous la souris
        hovered = self.get_click_tile(mouse)
        if hovered and hovered != self.__gameManager.get_selected_tile():
            q, r, _ = hovered.get_qrs()
            pos = self.hex_to_pixel(q, r)
            selected_tile = self.__gameManager.get_selected_tile()
            if selected_tile and selected_tile.is_restricted():
                self.draw_hexagon(screen, (255, 255, 255), pos, opacity=100)
            else:
                self.draw_hexagon(screen, (200, 200, 255), pos, opacity=60)

        # Dessine les trous sur certaines cases
        for tile in self.__all_tiles:
            if tile.get_hole() and 'hole' in self.__IMAGES:
                q, r, _ = tile.get_qrs()
                pos = self.hex_to_pixel(q, r)
                img = self.__IMAGES['hole']
                screen.blit(img, img.get_rect(center=pos))

        # Dessine les pions présents sur les cases occupées
        pawn_keys = {0:'pawn_red', 1:'pawn_blue', 2:'pawn_green', 3:'pawn_yellow'}
        for tile in self.__all_tiles:
            if tile.is_occupied():
                q, r, _ = tile.get_qrs()
                pos = self.hex_to_pixel(q, r)
                pawn = tile.get_pawn()
                pawn_key = pawn_keys.get(pawn.get_player(), 'pawn_red')
                if pawn_key in self.__IMAGES:
                    img = self.__IMAGES[pawn_key]
                    screen.blit(img, img.get_rect(center=pos))

        if self.__gameManager.get_phase() == "MOVE":
            possible_tiles = self.__gameManager.get_list_possible_move()
            color = "grey"
            for tile in possible_tiles:
                q, r, _ = tile.get_qrs()
                pos = self.hex_to_pixel(q,r)
                pygame.draw.circle(screen, color, (int(pos[0]), int(pos[1])), self.__hex_size//3)

        screen.set_clip(None)

        # Couleur fond panneau de droite
        pygame.draw.rect(screen, (15,15,28), panel_rect)
        pygame.draw.rect(screen, (40,40,65), panel_rect, 1)

        # Taille du panneau de droite
        px = grid + 12
        py = header_h + 16
        bw = panel - 24

        players = self.__gameManager.get_players()

        # Affiche la liste des joueurs
        for i in range(self.__n_players):
            player = players[i]
            active = (i == self.__gameManager.get_current_player().get_id())

            # Joueur éliminé
            if player.is_eliminated():
                player_color = self.__ui_config.dead_color
                text_color = self.__ui_config.dead_color
            else:
                player_color = self.__ui_config.player_colors[i]
                text_color = self.__ui_config.player_colors[i]

            # Boîte d'information du joueur
            box = pygame.Rect(px, py, bw, 60)
            pygame.draw.rect(screen, (45, 32, 65) if active else (25, 25, 45), box, border_radius=8)
            pygame.draw.rect(screen, player_color, box, 2, border_radius=8)
            pygame.draw.circle(screen, player_color, (px + 16, box.centery), 6)
            screen.blit(self.__font_ui.render(self.__player_names[i], True, text_color), (px + 30, box.top + 8))

            # Texte d'état du joueur
            if active and not player.is_eliminated():
                screen.blit(self.__font_ui.render("Your turn", True, self.__ui_config.your_turn_color), (px + 30, box.top + 32))
            elif player.is_eliminated():
                screen.blit(self.__font_ui.render("Eliminated", True, self.__ui_config.eliminated_color), (px + 30, box.top + 32))

            py += 68
        py += 8

        # Affiche le bandeau indiquant la phase actuelle
        py = self.draw_phase_banner(screen, px, py, bw)

        # Affiche le panneau des disques
        self.draw_disk_panel(screen, px, py, bw, 200)
        py += 210

        # Affiche la progression dans les plateaux
        self.draw_board_panel(screen, px, py, bw, 75)
        py += 85

        # Affiche le bouton pour passer le tour
        self.switch_player(screen, px, py, bw, 75)

        # Affiche le popup de confirmation de sortie
        if self.__show_quit_confirm:
            self.draw_quit_popup(screen)

    # Affiche une fenêtre de confirmation avant de quitter la scène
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

        self.__confirm_yes_rect = pygame.Rect(0, 0, btn_w, btn_h)
        self.__confirm_yes_rect.center = (w//2-85, box.top+135)
        pygame.draw.rect(screen, (180, 50, 50), self.__confirm_yes_rect, border_radius=8)
        yes_surf = self.__font_ui.render("YES, go scenes", True, (255, 255, 255))
        screen.blit(yes_surf, yes_surf.get_rect(center=self.__confirm_yes_rect.center))

        self.__confirm_no_rect = pygame.Rect(0, 0, btn_w, btn_h)
        self.__confirm_no_rect.center = (w//2+85, box.top+135)
        pygame.draw.rect(screen, (50, 130, 50), self.__confirm_no_rect, border_radius=8)
        no_surf = self.__font_ui.render("NO, go back", True, (255, 255, 255))
        screen.blit(no_surf, no_surf.get_rect(center=self.__confirm_no_rect.center))

    # Affiche la progression dans les différents plateaux de la partie
    def draw_board_panel(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=8)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=8)
        level = self.__grid_obj.get_level()
        max_level = self.__n_boards

        title = self.__font_ui.render(f"BOARD  {level}/{max_level}", True, (180, 180, 220))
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

    # Affiche le bouton permettant de passer le tour
    def switch_player(self, screen, x, y, w, h):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=8)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=8)

        title = self.__font_ui.render("Switch Player", True, (180, 180, 220))
        screen.blit(title, (x + 12, y + 8))

        self.__pass_turn_rect = pygame.Rect(x + 12, y + 38, w - 24, 26)
        pygame.draw.rect(screen, (100, 180, 255), self.__pass_turn_rect, border_radius=6)

        text = self.__font_ui.render("PASS TURN", True, (255, 255, 255))
        screen.blit(text, text.get_rect(center=self.__pass_turn_rect.center))
