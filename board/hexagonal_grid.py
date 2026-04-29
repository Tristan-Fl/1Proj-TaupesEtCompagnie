import random
from board.tile import Tile

class HexGrid:
    def __init__(self, game_mode, n_boards):
        self.__board = None
        self.__levelMap = 1
        self.__map = ""
        self.__pathPlateau = ""
        self.__raw_lines = []
        self.__n_boards = n_boards

        self.__used_holes = []
        self.__game_mode = game_mode

    def initialisationComplete(self):
        self.load_level_config()
        self.get_grid_by_files()
        if self.__game_mode == "custom":
            self.generate_random_map(self.get_nb_holes())
        self.initialise_board()
        return self.__board

    # Initialisation de la map en fonction du level
    def load_level_config(self):
        if self.__game_mode == "classic":
            if self.__levelMap == 1:
                self.__map = "board/map/map1.txt"
                self.__pathPlateau = "assets/plateau/board1.png"
                return True
            elif self.__levelMap == 2:
                self.__map = "board/map/map2.txt"
                self.__pathPlateau = "assets/plateau/board2.png"
                return True
            elif self.__levelMap == 3:
                self.__map = "board/map/map3.txt"
                self.__pathPlateau = "assets/plateau/board3.png"
                return True
            elif self.__levelMap == 4:
                self.__map = "board/map/map4.txt"
                self.__pathPlateau = "assets/plateau/board4.png"
                return True
            else:
                print("Problème initialisation de map")
                return False
        else :
            self.__map = "board/map/map_custom.txt"
            if self.__levelMap == 1:
                self.__pathPlateau = "assets/plateau/board1.png"
            elif self.__levelMap == 2:
                self.__pathPlateau = "assets/plateau/map_custom.png"
            elif self.__levelMap == 3:
                self.__pathPlateau = "assets/plateau/map_custom.png"
            elif self.__levelMap == 4:
                self.__pathPlateau = "assets/plateau/map_custom.png"
            elif self.__levelMap == 5:
                self.__pathPlateau = "assets/plateau/map_custom.png"
            elif self.__levelMap == 6:
                self.__pathPlateau = "assets/plateau/map_custom.png"
            return True

    # Obtention de la grille contenue dans map
    def get_grid_by_files(self):
        with open(self.__map, "r") as myFile:
            lignes = myFile.readlines()
        self.__raw_lines = [line.strip() for line in lignes if line.strip()]
        self.__board = [[int(c) for c in line if c != '.'] for line in self.__raw_lines]
        return True

    def generate_random_map(self, nb_holes):
        positions_zero = []
        for i, raw in enumerate(self.__raw_lines):
            for j, char in enumerate(raw):
                if char == '0':
                    positions_zero.append((i, j))

        available_pos = [p for p in positions_zero if p not in self.__used_holes]
        holes_choose = random.sample(positions_zero, min(nb_holes, len(available_pos)))

        self.__used_holes= holes_choose.copy()

        if self.__levelMap != 1:
            nb_specials = 4
            remaining_pos = [p for p in positions_zero if p not in holes_choose]
            special_chooses = random.sample(remaining_pos, min(nb_specials, len(remaining_pos)))

            for i, j in special_chooses:
                liste_raw = list(self.__raw_lines[i])
                liste_raw[j] = '6'
                self.__raw_lines[i] = ''.join(liste_raw)

        for i, j in holes_choose:
            liste_raw = list(self.__raw_lines[i])
            liste_raw[j] = '5'
            self.__raw_lines[i] = ''.join(liste_raw)

    # Initialisation de board en fonction de la map en créant les tiles
    def initialise_board(self):
        rows = len(self.__raw_lines)
        half = rows // 2
        max_len = max(len(l) for l in self.__raw_lines)

        for i, raw_line in enumerate(self.__raw_lines):
            r_coord = i - half
            tile_index = 0

            for col_idx, char in enumerate(raw_line):
                if char == '.':
                    continue

                q_coord = col_idx - max_len // 2
                s_coord = -q_coord - r_coord

                tile = Tile(q_coord, r_coord, s_coord)
                value = int(char)

                if value == 5:
                    tile.set_hole()
                elif value == 6:
                    tile.set_special()
                elif value == 7:
                    tile.set_restricted()

                self.__board[i][tile_index] = tile
                tile_index += 1

    def get_nb_holes(self):
        holes_by_board_level = {
            3: {1:13, 2:8, 3:1},
            4: {1:19, 2:8, 3:4, 4:1},
            5: {1:26, 2:13, 3:8, 4:4, 5:1},
            6: {1:26, 2:19, 3:13, 4:8, 5:4, 6:1}
        }[self.__n_boards][self.__levelMap]
        return holes_by_board_level

    # board
    def get_board(self):
        return self.__board

    # level
    def get_level(self):
        return self.__levelMap

    def set_level(self, level):
        self.__levelMap = level

    def get_all_tiles_flat(self):
        tiles = []
        for row in self.__board:
            for tile in row:
                tiles.append(tile)
        return tiles

    def get_path_plateau(self):
        return self.__pathPlateau
