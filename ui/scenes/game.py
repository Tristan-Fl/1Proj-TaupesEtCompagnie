import math
import os
import pygame
from ui.scenes.base_scene import BaseScene
from ui.hex_render import HexRenderer
from gameLogic.game_manager import GameManager


class GameScene(BaseScene):
    """
    Scène principale du jeu qui gère le rendu de la grille hexagonale,
    les interactions des joueurs, les phases de jeu et l'UI latérale.
    Hérite de BaseScene pour accéder au director, à la config UI et aux utilitaires.
    """

    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.game_zoom

        # Image de fond sous le plateau
        bg_path = self._utils.get_path(self._ui_config.asset_files['BG_game'])
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None


        # Titre centré dans le header
        self.__font_title = pygame.font.Font(None, 36)
        # Labels UI (joueurs, boutons)
        self.__font_ui = pygame.font.Font(None, 28)
        # Bannière de phase
        self.__font_phase = pygame.font.Font(None, 30)
        # Valeur de disque active (fallback sans image)
        self.__font_big = pygame.font.Font(None, 90)

        # Configuration de la partie (transmise par le director)
        cfg = director.game_config
        self.__n_players = cfg.get("players")
        self.__game_mode = cfg.get("mode")
        self.__n_boards = cfg.get("boards") or 4
        self.__rotations = cfg.get("rotations", [0, 0, 0, 0])

        self.__player_names = [f"PLAYER {i + 1}" for i in range(self.__n_players)]
        # Zone cliquable du bouton QUIT
        self.__back_rect = pygame.Rect(10, 8, 90, 34)

        # Logique de jeu
        self.__gameManager = GameManager(self.__game_mode, self.__n_players, self.__n_boards)
        self.__all_tiles = self.__gameManager.get_all_tiles_flat() # Liste plate de toutes les tuiles

        # Rendu hexagonal
        self.__hex = HexRenderer()
        self.__hex_size = 35 # Rayon d'un hexagone en pixels (recalculé au layout)
        self.__offset_x = 0 # Décalage de centrage X de la grille
        self.__offset_y = 0 # Décalage de centrage Y de la grille
        self.__current_board = 0 # Index du plateau actuellement affiché
        self.__last_grid_rect = None # Cache : évite de recalculer le layout si la zone n'a pas changé
        self.__bg_hex_image = None # Image de fond du plateau (chargée et rotée dynamiquement)
        self.__bg_hex_pos = (0, 0)

        # Assets graphiques
        self.__IMAGES = {}
        self.load_assets(35) # Charge et met à l'échelle

        # État UI
        self.__disk_rects = [] # Liste de (Rect, index) pour la détection de clic sur les disques
        self.__pass_turn_rect = pygame.Rect(0, 0, 0, 0) # Bouton PASS TURN (positionné au draw)
        self.__show_quit_confirm = False # Affiche ou non la popup de confirmation de quitte
        self.__confirm_yes_rect = pygame.Rect(0, 0, 0, 0)
        self.__confirm_no_rect = pygame.Rect(0, 0, 0, 0)

    def load_assets(self, size):
        """
        Charge et met à l'échelle depuis la config UI.
        Chaque image est dans un carré calculé à partir du diamètre interne
        de l'hexagone (size) avec un facteur d'échelle différent selon le type.
        Appelé à l'init puis à chaque recalcul de layout pour que la taille des hexa change.
        """
        for key, filename in self._ui_config.asset_files.items():
            path = self._utils.get_path(filename)
            if not os.path.isfile(path):
                continue
            try:
                img = pygame.image.load(path).convert_alpha()
                d_in = math.sqrt(3) * size # Diamètre interne de l'hexagone
                factor = 0.98 if key.startswith('H') else 1.20 # Les trous sont légèrement plus petits
                side = int(d_in / math.sqrt(2) * factor)
                self.__IMAGES[key] = self._utils.scale_contain(img, side, side)
            except pygame.error:
                print(f"Erreur chargement : {filename}")

    def px(self, q, r):
        """
        Convertit des coordonnées axiales (q, r) en pixels à l'écran,
        en tenant compte de la taille des hexa, des offsets et de la rotation du plateau courant.
        """
        return self.__hex.hex_to_pixel(
            q, r,
            self.__hex_size,
            self.__offset_x, self.__offset_y,
            self.__rotations, self.__current_board
        )

    def compute_grid_layout(self, grid_rect):
        """
        Recalcule des hexagones et les offsets pour que la grille
        tienne dans le grid_rect.
        Charge et oriente aussi l'image de fond du plateau.
        Ce calcul n'est déclenché que si grid_rect a changé depuis le dernier frame.
        """
        # Calcul des paramètres de rendu (hex_size, offset) via HexRenderer
        self.__hex_size, self.__offset_x, self.__offset_y = self.__hex.compute_layout(
            self.__all_tiles, grid_rect
        )

        # Calcul de la bounding box pixel de toutes les tuiles
        positions = [self.px(*t.get_qrs()[:2]) for t in self.__all_tiles]
        hw = (math.sqrt(3) / 2) * self.__hex_size # Demi-largeur d'un hexagone
        hh = self.__hex_size # Demi-hauteur d'un hexagone
        xs = [p[0] for p in positions]
        ys = [p[1] for p in positions]
        left, right = min(xs) - hw, max(xs) + hw
        top,  bot   = min(ys) - hh, max(ys) + hh
        gw, gh = int(right - left), int(bot - top)

        # Chargement, rotation et mise à l'échelle de l'image de fond
        self.__bg_hex_pos = (int(left), int(top))
        board_key = f'B{self.__gameManager.get_current_level()}'
        bg_path = self._utils.get_path(self._ui_config.asset_files.get(board_key, ''))
        if os.path.isfile(bg_path):
            orig = pygame.image.load(bg_path).convert_alpha()
            scale = 1.15 # Marge grille

            ang_offset = 0.035
            angle_deg  = self.__rotations[self.__current_board] * 60 + ang_offset

            # La rotation agrandit le contenu avec rot_scale compense pour éviter le crop
            rot_scale = abs(math.cos(math.radians(angle_deg))) + abs(math.sin(math.radians(angle_deg)))

            if angle_deg == 180 + ang_offset:
                # Cas 180° ajustement manuel
                bw, bh = int(gw * scale * rot_scale - 20), int(gh * scale * rot_scale + 25)
                orig = pygame.transform.rotate(orig, -angle_deg)
            elif angle_deg != 0 + ang_offset:
                # Autres angles 60° 120° 240° 300°
                bw, bh = int(gw * scale * rot_scale - 50), int(gh * scale * rot_scale + 60)
                orig = pygame.transform.rotate(orig, -angle_deg)
            else:
                # Angle 0 pas de rotation mise à l'échelle
                bw, bh = int(gw * scale), int(gh * scale)

            self.__bg_hex_image = pygame.transform.smoothscale(orig, (bw, bh))
            # Recentrage l'image agrandie reste centrée sur la grille
            self.__bg_hex_pos = (int(left - (bw - gw) / 2), int(top - (bh - gh) / 2))
        else:
            self.__bg_hex_image = None

        # Recharge les assets à la nouvelle taille de l'hexagone
        self.load_assets(self.__hex_size)
        self.__last_grid_rect = grid_rect.copy()

    # Dessin utilitaire
    def draw_dashed_line(self, surface, a, b):
        """
        Trace une ligne pointillée rouge entre les points a et b.
        Utilisée pour matérialiser la ligne restreinte en mode 2 joueurs.
        """
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = (dx * dx + dy * dy) ** 0.5
        if length == 0:
            return
        dx, dy = dx / length, dy / length
        step = 12 # Espacement entre les tirets
        for i in range(6):
            s, e = i * step, i * step + 8
            p1 = (int(a[0] + dx * s), int(a[1] + dy * s))
            p2 = (int(a[0] + dx * min(e, length)), int(a[1] + dy * min(e, length)))
            pygame.draw.line(surface, (255, 0, 0), p1, p2, 2)

    def draw_hex_edges(self, surface):
        """
        Dessine les arêtes entre tuiles adjacentes et un rond sur chaque tuile.
        Les arêtes entre une case centrale (0,0) et une case restreinte (7) sont en pointillés
        (seulement en mode 2 joueurs pour délimiter les territoires).
        La gestion des cases spéciales ce trouve ici.
        """
        tile_set = {(t.get_qrs()[0], t.get_qrs()[1]): t for t in self.__all_tiles}
        drawn = set()
        neighbors = [(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
        center_qr = (0, 0)

        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pa = self.px(q, r)

            for dq, dr in neighbors:
                nq, nr = q + dq, r + dr
                if (nq, nr) not in tile_set:
                    continue

                # Évite de dessiner deux fois la même arête (on trie la paire)
                edge = tuple(sorted(((q, r), (nq, nr))))
                if edge in drawn:
                    continue
                drawn.add(edge)

                pb = self.px(nq, nr)
                # Arête entre zone centrale et zone restreinte en pointillés en 2J
                if (((tile.is_restricted() and (nq, nr) == center_qr) or
                     ((q, r) == center_qr and tile_set[(nq, nr)].is_restricted()))
                        and self.__n_players == 2):
                    self.draw_dashed_line(surface, (int(pa[0]), int(pa[1])),(int(pb[0]), int(pb[1])))
                else:
                    pygame.draw.line(surface, (255, 0, 0),
                                     (int(pa[0]), int(pa[1])),
                                     (int(pb[0]), int(pb[1])), 2)

        # Point indicateur sur chaque tuile (plus gros si case spéciale)
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pos  = self.px(q, r)
            size = 10 if tile.get_special() else 5
            pygame.draw.circle(surface, (255, 0, 0), (int(pos[0]) + 1, int(pos[1])), size)

    # Logique de phase
    def process_phase(self, mouse_pos):
        """
        Autorise le clic de la souris à l'action correspondant à la phase de jeu.
        Chaque phase a sa propre logique d'interaction avec la grille ou les disques.
        (Penser à faire le lien avec les placement pour que la doc soit plus sympa)
        """
        tile = self.get_click_tile(mouse_pos)
        gm = self.__gameManager

        if gm.get_phase() == "PLACEMENT":
            # Tente de poser un pion sélectionne la tuile visuel
            if tile:
                if not gm.place_pawn(tile):
                    gm.set_selected_tile(tile)
                else:
                    gm.set_selected_tile(None)

        elif gm.get_phase() == "WAIT_DISK":
            # Le joueur doit choisir un disque face cachée dans son stock
            disk = self.handle_disk_click(mouse_pos)
            if disk and disk.is_hidden():
                disks = gm.get_current_player().get_disk_list()
                index = next((i for i, d in enumerate(disks) if d == disk), None)
                gm.pick_disk(index)

        elif gm.get_phase() == "SELECT_PAWN":
            # Le joueur clique sur une de ses tuiles occupées pour choisir le pion à bouger
            if tile and tile.is_occupied():
                selected = gm.select_pawn(tile.get_pawn())
                gm.set_selected_tile(tile if selected else None)

        elif gm.get_phase() == "MOVE":
            if tile and tile.is_occupied():
                pawn = tile.get_pawn()
                # Clic sur un pion du joueur courant : reselection (annule le choix précédent)
                if pawn.get_player() == gm.get_current_player().get_id():
                    gm.reset_to_select()
                    gm.set_selected_tile(None)
                    if gm.select_pawn(pawn):
                        gm.set_selected_tile(tile)
                    return
            # Clic sur une case de destination
            if tile:
                if gm.move_pawn(tile):
                    if not gm.check_special_case(tile):
                        gm.set_selected_tile(None)
                        gm.end_turn()

    def handle_disk_click(self, mouse_pos):
        """
        Retourne le disque cliqué par le joueur dans le panneau latéral,
        ou None si aucun disque n'est sous la souris.
        """
        disks = self.__gameManager.get_current_player().get_disk_list()
        for rect, i in self.__disk_rects:
            if rect.collidepoint(mouse_pos):
                return disks[i]
        return None

    def get_click_tile(self, mouse_pos):
        """
        Retourne la tuile la plus proche du clic, si elle est dans le rayon d'un hexagone.
        Algorithme distance euclidienne au carré vers chaque centre de tuile.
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

    # Événements et mise à jour
    def handle_event(self, event):
        """Gestion des interactions pour les clics de souris et la touche Échap."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Si le popup de confirmation est ouverte, on intercepte tous les clics
            if self.__show_quit_confirm:
                if self.__confirm_yes_rect.collidepoint(event.pos):
                    self._director.change_scene("main")
                elif self.__confirm_no_rect.collidepoint(event.pos):
                    self.__show_quit_confirm = False
                return

            if self.__back_rect.collidepoint(event.pos):
                self.__show_quit_confirm = True
                return
            if self.__pass_turn_rect.collidepoint(event.pos):
                self.__gameManager.pass_turn()
                return

            self.process_phase(event.pos)

        # Échap toggle du popup de quitte
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.__show_quit_confirm = not self.__show_quit_confirm

    def update(self):
        """
        Appelé chaque frame avant le draw.
        Détecte les transitions de phase critiques :
        - GAME_OVER : passage à la scène de victoire
        - GRID_OVER : changement de plateau et réinitialisation du layout
        """
        gm = self.__gameManager
        if gm.get_phase() == "GAME_OVER":
            # Stocke les données finales dans la config du director pour la scène de victoire
            cfg = self._director.game_config
            cfg["winner"] = gm.get_winner()
            cfg["final_tiles"] = self.__all_tiles
            cfg["final_rotations"] = self.__rotations
            cfg["final_board"] = self.__current_board
            self._director.change_scene("victory")
            return

        if gm.get_phase() == "GRID_OVER":
            # Tente de passer au plateau suivant
            if gm.change_grid():
                self.__all_tiles = gm.get_all_tiles_flat()
                self.__last_grid_rect = None # Force le recalcul du layout au prochain draw
                if gm.get_phase() != "GAME_OVER":
                    gm.set_phase("WAIT_DISK") # Le joueur doit piocher un disque sur le nouveau plateau

    # Dessin principal
    def draw(self, screen):
        """
        Rendu complet de la scène :
        - header
        - grille hexagonale
        - panneau latéral (joueurs, phase, disques, plateau, pass-turn)
        + popup de confirmation de quitte si active.
        """
        w, h = screen.get_size()
        header_h = 50
        grid_w = int(w * 0.78) # 78 % de la largeur pour la grille
        panel_w = w - grid_w
        dark, mid = (20, 20, 35), (35, 35, 55)

        header_rect = pygame.Rect(0, 0, w, header_h)
        grid_rect = pygame.Rect(0, header_h, grid_w,  h - header_h)
        panel_rect = pygame.Rect(grid_w, header_h, panel_w, h - header_h)
        mouse = pygame.mouse.get_pos()

        # Image de fond global
        if self.__background:
            screen.blit(pygame.transform.smoothscale(self.__background, (w, h)), (0, 0))
        else:
            screen.fill((20, 20, 35))

        # Recalcul du layout uniquement si la zone grille a changé (resize ou premier frame)
        if self.__last_grid_rect != grid_rect:
            self.compute_grid_layout(grid_rect)

        # Header
        header_surf = pygame.Surface((w, header_h), pygame.SRCALPHA)
        header_surf.fill((20, 20, 35, 200))
        screen.blit(header_surf, (0, 0))
        col = (255,255,255) if self.__back_rect.collidepoint(mouse) else (140,140,160)
        pygame.draw.rect(screen, mid,  self.__back_rect, border_radius=6)
        pygame.draw.rect(screen, col,  self.__back_rect, 2, border_radius=6)
        screen.blit(self.__font_ui.render("QUIT", True, col),
                    self.__font_ui.render("QUIT", True, col).get_rect(center=self.__back_rect.center))
        screen.blit(self.__font_title.render("TAUPES ET COMPAGNIES", True, (240,255,255)),
                    self.__font_title.render("TAUPES ET COMPAGNIES", True, (240,255,255))
                    .get_rect(center=(w // 2, header_h // 2)))

        # Zone grille
        grid_surf = pygame.Surface((grid_w, h - header_h), pygame.SRCALPHA)
        grid_surf.fill((20, 20, 35, 160))
        screen.blit(grid_surf, (0, header_h))
        screen.set_clip(grid_rect) # Clippe pour ne pas déborder dans le panneau

        if self.__bg_hex_image:
            screen.blit(self.__bg_hex_image, self.__bg_hex_pos)

        self.draw_hex_edges(screen)

        # Rendu des hexagones opacity 0 = invisible sauf bordure pour diff avec hover
        cfg = self._ui_config
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            HexRenderer.draw_hexagon(screen, cfg.get_tile_color(tile),self.px(q, r), self.__hex_size,opacity=0, border_width=0)

        # Surbrillance de la tuile sélectionnée (couleur du joueur courant)
        sel = self.__gameManager.get_selected_tile()
        if sel:
            q, r, _ = sel.get_qrs()
            color = cfg.player_colors[self.__gameManager.get_current_player().get_id()]
            HexRenderer.draw_hexagon(screen, color, self.px(q, r), self.__hex_size, opacity=180, border_color=color, border_width=3)

        # Surbrillance de la tuile survolée (différente selon si zone restreinte sélectionnée)
        hovered = self.get_click_tile(mouse)
        if hovered and hovered != sel:
            q, r, _ = hovered.get_qrs()
            col = (255,255,255) if (sel and sel.is_restricted()) else (200,200,255)
            HexRenderer.draw_hexagon(screen, col, self.px(q, r), self.__hex_size,
                                     opacity=60 if col != (255,255,255) else 100)

        # Dessin des trous
        for tile in self.__all_tiles:
            if tile.get_hole():
                hole_key = f'H{tile.get_hole()}'
                if hole_key in self.__IMAGES:
                    q, r, _ = tile.get_qrs()
                    img = self.__IMAGES[hole_key]
                    screen.blit(img, img.get_rect(center=self.px(q, r)))

        # Dessin des pions (sprite sélectionné selon le joueur propriétaire)
        pawn_keys = {0:'Red', 1:'Blue', 2:'Green', 3:'Yellow'}
        for tile in self.__all_tiles:
            if tile.is_occupied():
                q, r, _ = tile.get_qrs()
                key = pawn_keys.get(tile.get_pawn().get_player(), 'Red')
                if key in self.__IMAGES:
                    img = self.__IMAGES[key]
                    screen.blit(img, img.get_rect(center=self.px(q, r)))

        # Indicateurs de déplacement possible (cercle jaune = case spéciale, gris = normal)
        if self.__gameManager.get_phase() == "MOVE":
            for tile in self.__gameManager.get_list_possible_move():
                q, r, _ = tile.get_qrs()
                color = "yellow" if tile.get_special() else "grey"
                pos = self.px(q, r)
                pygame.draw.circle(screen, color,(int(pos[0]), int(pos[1])), self.__hex_size // 3)

        screen.set_clip(None)    # Libère le clipping pour le panneau latéral

        # Panneau latéral
        panel_surf = pygame.Surface((panel_w, h - header_h), pygame.SRCALPHA)
        panel_surf.fill((15, 15, 28, 220))
        screen.blit(panel_surf, (grid_w, header_h))
        pygame.draw.rect(screen, (40,40,65), panel_rect, 1)
        px, py, bw = grid_w + 12, header_h + 16, panel_w - 24

        # Cartes joueurs
        for i, player in enumerate(self.__gameManager.get_players()):
            active = (i == self.__gameManager.get_current_player().get_id())
            p_color = cfg.dead_color if player.is_eliminated() else cfg.player_colors[i]
            box = pygame.Rect(px, py, bw, 60)
            pygame.draw.rect(screen, (45,32,65) if active else (25,25,45), box, border_radius=8)
            pygame.draw.rect(screen, p_color, box, 2, border_radius=8)
            pygame.draw.circle(screen, p_color, (px + 16, box.centery), 6)  # Pastille couleur joueur
            screen.blit(self.__font_ui.render(self.__player_names[i], True, p_color), (px + 30, box.top + 8))
            if active and not player.is_eliminated():
                screen.blit(self.__font_ui.render("Your turn", True, cfg.your_turn_color), (px + 30, box.top + 32))
            elif player.is_eliminated():
                screen.blit(self.__font_ui.render("Eliminated", True, cfg.eliminated_color), (px + 30, box.top + 32))
            py += 68

        py += 8

        # Widgets empilés verticalement dans le panneau
        py = self.draw_phase_banner(screen, px, py, bw)
        self.draw_disk_panel(screen, px, py, bw, 200)
        py += 210
        self.draw_board_panel(screen, px, py, bw, 75)
        py += 85
        self.draw_pass_turn(screen, px, py, bw, 75)

        if self.__show_quit_confirm:
            self.draw_quit_popup(screen)

    # Widgets du panneau latéral
    def draw_phase_banner(self, screen, px, py, bw):
        """
        Affiche un bandeau coloré indiquant la phase de jeu en cours.
        La couleur et le label sont définis dans `ui_config` puis `PHASE_LABELS`.
        Retourne la coordonnée Y après le bandeau.
        """
        phase = self.__gameManager.get_phase()
        label, color = self._ui_config.PHASE_LABELS.get(phase, (phase, (200,200,200)))
        box  = pygame.Rect(px, py, bw, 38)
        surf = pygame.Surface((bw, 38), pygame.SRCALPHA)
        surf.fill((*color, 40)) # Fond semi-transparent de la couleur de phase
        screen.blit(surf, (px, py))
        pygame.draw.rect(screen, color, box, 2, border_radius=6)
        screen.blit(self.__font_phase.render(label, True, color), self.__font_phase.render(label, True, color).get_rect(center=box.center))
        return py + 48

    def draw_disk_panel(self, screen, x, y, w, h):
        """
        Affiche les disques du joueur courant :
        - En phase WAIT_DISK : grille de disques face cachée, cliquables.
        - En phase de déplacement : affiche en grand le disque actif (valeur révélée).
        Les disques déjà utilisés is_hidden() == False sont affichés différemment.
        """
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22,22,42), box, border_radius=10)
        pygame.draw.rect(screen, (55,55,80), box, 1, border_radius=10)
        screen.blit(self.__font_ui.render("DISKS", True, (120,120,160)), (x+12, y+10))

        player = self.__gameManager.get_current_player()
        disks = player.get_disk_list()
        if not disks:
            return

        phase = self.__gameManager.get_phase()
        mouse_pos = pygame.mouse.get_pos()
        self.__disk_rects = []
        active_val = self.__gameManager.get_disk_value()

        if active_val is not None and phase in ("SELECT_PAWN","MOVE","END_TURN"):
            big = min(w - 40, 100)
            br  = pygame.Rect(x + (w - big)//2, y + 35, big, big)
            # Halo doré autour du disque actif
            glow = pygame.Surface((big+20, big+20), pygame.SRCALPHA)
            pygame.draw.rect(glow, (255,210,80,60), glow.get_rect(), border_radius=14)
            screen.blit(glow, (br.x-10, br.y-10))
            pygame.draw.rect(screen, (255,210,80), br, 2, border_radius=10)
            key = f'D{active_val}'
            if key in self.__IMAGES:
                screen.blit(pygame.transform.smoothscale(self.__IMAGES[key], (big,big)), br.topleft)
            else:
                # Fallback texte si le sprite n'est pas disponible
                pygame.draw.rect(screen, (180,140,60), br, border_radius=10)
                screen.blit(self.__font_big.render(str(active_val), True, (255,255,255)), self.__font_big.render(str(active_val), True, (255,255,255)).get_rect(center=br.center))
            screen.blit(self.__font_phase.render(f"VALUE  {active_val}", True, (255,210,80)), self.__font_phase.render(f"VALUE  {active_val}", True, (255,210,80)).get_rect(centerx=x+w//2, top=br.bottom+6))
        else:
            # Grille de disques (3 par ligne)
            disk_size = min(70, (w-40)//3-10)
            padding = 10
            per_row = 3
            total_row_w = per_row*disk_size + (per_row-1)*padding
            sx = x + (w-total_row_w)//2
            sy = y + 38

            for i, disk in enumerate(disks):
                col, row = i % per_row, i // per_row
                dx = sx + col*(disk_size+padding)
                dy = sy + row*(disk_size+padding)
                rect = pygame.Rect(dx, dy, disk_size, disk_size)
                self.__disk_rects.append((rect, i))

                hovered = rect.collidepoint(mouse_pos) and phase == "WAIT_DISK"
                alpha   = 255 if disk.is_hidden() else 80  # Disques utilisés plus transparents

                if hovered:
                    # Surbrillance au survol (uniquement en phase de sélection de disque)
                    glow = pygame.Surface((disk_size+10, disk_size+10), pygame.SRCALPHA)
                    glow.fill((255,255,255,40))
                    screen.blit(glow, (dx-5, dy-5))
                    pygame.draw.rect(screen, (255,255,255),pygame.Rect(dx-3, dy-3, disk_size+6, disk_size+6), 2, border_radius=8)
                key = 'D_return' if disk.is_hidden() else f'D{disk.get_value()}'
                if key in self.__IMAGES:
                    img = pygame.transform.smoothscale(self.__IMAGES[key], (disk_size,disk_size)).copy()
                    img.set_alpha(alpha)
                    screen.blit(img, (dx, dy))
                else:
                    # Fallback cercle coloré
                    color = (80,80,120) if disk.is_hidden() else (100,80,40)
                    surf = pygame.Surface((disk_size,disk_size), pygame.SRCALPHA)
                    pygame.draw.circle(surf, (*color, alpha), (disk_size//2, disk_size//2), disk_size//2)
                    screen.blit(surf, (dx, dy))

    def draw_board_panel(self, screen, x, y, w, h):
        """
        Affiche l'indicateur de progression entre les plateaux sous forme
        d'une barre de progression avec points marqueurs à chaque étape.
        """
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22,22,42), box, border_radius=8)
        pygame.draw.rect(screen, (55,55,80), box, 1, border_radius=8)

        level, max_l = self.__gameManager.get_current_level(), self.__n_boards
        screen.blit(self.__font_ui.render(f"BOARD  {level}/{max_l}", True, (180,180,220)), (x+12, y+10))

        # Barre de progression
        bx, by, bw2, bh = x+12, y+42, w-24, 14

        pygame.draw.rect(screen, (40,40,65), pygame.Rect(bx,by,bw2,bh), border_radius=6)
        pygame.draw.rect(screen, (100,180,255), pygame.Rect(bx,by,int(bw2*(level/max_l)),bh), border_radius=6)

        # Points repères à chaque plateau
        for i in range(1, max_l+1):
            dx = bx + int(bw2*(i/max_l))
            pygame.draw.circle(screen, (100,180,255) if i<=level else (60,60,90), (dx, by+bh//2), 5)

    def draw_pass_turn(self, screen, x, y, w, h):
        """
        Affiche le bouton PASS TURN permettant de passer la main au joueur suivant
        sans effectuer d'action. Met aussi à jour __pass_turn_rect pour la détection de clic.
        """
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22,22,42), box, border_radius=8)
        pygame.draw.rect(screen, (55,55,80), box, 1, border_radius=8)
        screen.blit(self.__font_ui.render("Switch Player", True, (180,180,220)), (x+12, y+8))

        self.__pass_turn_rect = pygame.Rect(x+12, y+38, w-24, 26)
        pygame.draw.rect(screen, (100,180,255), self.__pass_turn_rect, border_radius=6)

        screen.blit(self.__font_ui.render("PASS TURN", True, (255,255,255)),self.__font_ui.render("PASS TURN", True, (255,255,255)).get_rect(center=self.__pass_turn_rect.center))

    def draw_quit_popup(self, screen):
        """
        Affiche une popup de confirmation de quitte par-dessus la scène (overlay semi-opaque).
        Les rects YES/NO sont mis à jour ici pour la détection de clic dans handle_event.
        """
        w, h = screen.get_size()

        # Overlay sombre
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))

        # Boîte de dialogue centrée
        bw2, bh2 = 420, 200
        box = pygame.Rect(0,0,bw2,bh2)

        box.center = (w//2, h//2)
        pygame.draw.rect(screen, (20,20,38), box, border_radius=14)
        pygame.draw.rect(screen, (80,80,140), box, 2, border_radius=14)

        font_msg = pygame.font.Font(None, 38)
        screen.blit(font_msg.render("You want to quit ?", True, (240,255,255)), font_msg.render("You want to quit ?", True, (240,255,255)).get_rect(center=(w//2, box.top+55)))

        bw3, bh3 = 140, 48

        # Bouton YES (rouge)
        self.__confirm_yes_rect = pygame.Rect(0,0,bw3,bh3)
        self.__confirm_yes_rect.center = (w//2-85, box.top+135)

        pygame.draw.rect(screen, (180,50,50), self.__confirm_yes_rect, border_radius=8)

        screen.blit(self.__font_ui.render("YES", True, (255,255,255)), self.__font_ui.render("YES", True, (255,255,255)).get_rect(center=self.__confirm_yes_rect.center))

        # Bouton NO (vert)
        self.__confirm_no_rect = pygame.Rect(0,0,bw3,bh3)
        self.__confirm_no_rect.center = (w//2+85, box.top+135)

        pygame.draw.rect(screen, (50,130,50), self.__confirm_no_rect, border_radius=8)
        screen.blit(self.__font_ui.render("NO", True, (255,255,255)), self.__font_ui.render("NO", True, (255,255,255)).get_rect(center=self.__confirm_no_rect.center))