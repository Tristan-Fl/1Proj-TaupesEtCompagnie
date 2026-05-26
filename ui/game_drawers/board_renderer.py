import math
import os
import pygame

class BoardRenderer:

    def __init__(self, director, game_manager, hex_renderer, all_tiles, images, images_orig, rotations, n_players):
        self._director = director
        self._ui_config = director.ui_config
        self._utils = director.utils

        self.__gameManager = game_manager
        self.__hex = hex_renderer

        self.__all_tiles = all_tiles

        self.__IMAGES = images
        self.__IMAGES_ORIG = images_orig

        self.__rotations = rotations
        self.__n_players = n_players

        self.__hex_size = 0
        self.__offset_x = 0
        self.__offset_y = 0
        self.__current_board = 0
        self.__last_grid_rect = None

        self.__bg_hex_image = None
        self.__bg_hex_pos = (0, 0)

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
                # Stocke l'original haute résolution
                if key not in self.__IMAGES_ORIG:
                    self.__IMAGES_ORIG[key] = img

                d_in = math.sqrt(3) * size
                factor = 0.98 if key.startswith('H') else 1.20
                side = int(d_in / math.sqrt(2) * factor)
                self.__IMAGES[key] = self._utils.scale_contain(img, side, side)
            except pygame.error:
                pass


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
        # Calcul des paramètres de rendu (hex_size, offset) via self.__hex
        self.__hex_size, self.__offset_x, self.__offset_y = self.__hex.compute_layout(
            self.__all_tiles, grid_rect
        )

        # Calcul de la bounding box pixel de toutes les tuiles
        positions = [self.px(*t.get_qrs()[:2]) for t in self.__all_tiles]
        hw = (math.sqrt(3) / 2) * self.__hex_size  # Demi-largeur d'un hexagone
        hh = self.__hex_size  # Demi-hauteur d'un hexagone
        xs = [p[0] for p in positions]
        ys = [p[1] for p in positions]
        left, right = min(xs) - hw, max(xs) + hw
        top, bot = min(ys) - hh, max(ys) + hh
        gw, gh = int(right - left), int(bot - top)

        # Chargement, rotation et mise à l'échelle de l'image de fond
        self.__bg_hex_pos = (int(left), int(top))
        board_key = f'B{self.__gameManager.get_current_level()}'
        bg_path = self._utils.get_path(self._ui_config.asset_files.get(board_key, ''))
        if os.path.isfile(bg_path):
            orig = pygame.image.load(bg_path).convert_alpha()
            scale = 1.15  # Marge grille
            angle_deg = self.__rotations[self.__current_board] * 60

            # La rotation agrandit le contenu avec rot_scale compense pour éviter le crop
            rot_scale = abs(math.cos(math.radians(angle_deg))) + abs(math.sin(math.radians(angle_deg)))

            if angle_deg != 0:
                # Autres angles 60° 120° 180° 240° 300°
                bw, bh = int(gw * scale * rot_scale - 25), int(gh * scale * rot_scale + 25)
                orig = pygame.transform.rotate(orig, -angle_deg)
            else:
                # Angle 0 pas de rotation mise à l'échelle
                bw, bh = int(gw * scale - 15), int(gh * scale + 15)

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
        cfg = self._ui_config
        level = self.__gameManager.get_current_level()
        edge_color = cfg.line_board_color[(level - 1) % len(cfg.line_board_color)]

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
            pygame.draw.line(surface, edge_color, p1, p2, 2)

    def draw_hex_edges(self, surface):
        """
        Dessine les arêtes entre tuiles adjacentes et un rond sur chaque tuile.
        Les arêtes entre une case centrale (0,0) et une case restreinte (7) sont en pointillés
        (seulement en mode 2 joueurs pour délimiter les territoires).
        La gestion des cases spéciales ce trouve ici.
        """
        cfg = self._ui_config
        level = self.__gameManager.get_current_level()
        edge_color = cfg.line_board_color[(level - 1) % len(cfg.line_board_color)]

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
                    pygame.draw.line(surface, edge_color,
                                     (int(pa[0]), int(pa[1])),
                                     (int(pb[0]), int(pb[1])), 2)

        # Point indicateur sur chaque tuile (plus gros si case spéciale)
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            pos  = self.px(q, r)
            size = 10 if tile.get_special() else 5
            pygame.draw.circle(surface, edge_color, (int(pos[0]) + 1, int(pos[1])), size)