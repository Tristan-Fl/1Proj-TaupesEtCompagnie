from board.tile import Tile

class HexGrid:
    def __init__(self, level):
        self.__board = None
        self.__levelMap = level
        self.__map = ""
        self.__raw_lines = []

    def get_level(self):
        return self.__levelMap

    def set_level(self, level):
        self.__levelMap = level

    def initialise_level(self):
        if self.__levelMap == 1:
            self.__map = "board/map/map1.txt"
            return True
        elif self.__levelMap == 2:
            self.__map = "board/map/map2.txt"
            return True
        elif self.__levelMap == 3:
            self.__map = "board/map/map3.txt"
            return True
        elif self.__levelMap == 4:
            self.__map = "board/map/map4.txt"
            return True
        else:
            print("Problème initialisation de map")
            return False

    def get_board(self):
        return self.__board

    def get_grid(self):
        with open(self.__map, "r") as myFile:
            lignes = myFile.readlines()
        self.__raw_lines = [line.strip() for line in lignes if line.strip()]
        self.__board = [[int(c) for c in line if c != '.'] for line in self.__raw_lines]
        return True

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

                self.__board[i][tile_index] = tile
                tile_index += 1

    def display_grid(self):
        for i in range(len(self.__board)):
            for j in range(len(self.__board[i])):
                tile = self.__board[i][j]
                if tile.is_occupied():
                    print("P", end="")
                elif tile.get_hole():
                    print("T", end="")
                elif tile.get_special():
                    print("S", end="")
                else:
                    print(".", end="")
            print()