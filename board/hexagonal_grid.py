from board.tile import Tile

class HexGrid:
    def __init__(self, game_mode, level = 1):
        self.__board = None
        self.__levelMap = level
        self.__map = ""
        self.__pathPlateau = ""
        self.__raw_lines = []

        self.__game_mode = game_mode

    def initialisationComplete(self):
        if self.__game_mode == "classic":
            self.load_level_config()
            self.get_grid_by_files()
        self.initialise_board()
        return self.__board

    # Initialisation de la map en fonction du level
    def load_level_config(self):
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

    def get_path_plateau(self):
        return self.__pathPlateau

    # Obtention de la grille contenue dans map
    def get_grid_by_files(self):
        with open(self.__map, "r") as myFile:
            lignes = myFile.readlines()
        self.__raw_lines = [line.strip() for line in lignes if line.strip()]
        self.__board = [[int(c) for c in line if c != '.'] for line in self.__raw_lines]
        return True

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