from board.tile import Tile

class HexGrid:
    def __init__(self, level):
        self.__board = None
        self.__levelMap = level
        self.__map = ""

    def get_level(self):
        return self.__levelMap

    def set_level(self, level):
        self.__levelMap = level

    def initialise_level(self):
        if self.__levelMap == 1:
            self.__map = "board/map/map1.txt"
            return True
        elif self.__levelMap == 2:
            self.__map = "../../board/map/map2.txt"
            return True
        elif self.__levelMap == 3:
            self.__map = "../../board/map/map3.txt"
            return True
        elif self.__levelMap == 4:
            self.__map = "../../board/map/map4.txt"
            return True
        else:
            print("Problème initialisation de map")
            return False

    def get_board(self):
        return self.__board

    def get_grid(self):
        with open(self.__map, "r") as myFile:
            lignes = myFile.readlines()
        lignes = [line.strip() for line in lignes]
        self.__board = [[int(c) for c in line if c.isdigit()] for line in lignes]
        return True

    def initialise_board(self):
        rows = len(self.__board)
        for i in range(rows):
            cols = len(self.__board[i])
            for j in range(cols):
                q, r = j, i
                s = -q - r
                tile = Tile(q, r, s)
                value = self.__board[i][j]

                if value == 5:
                    tile.set_hole()
                elif value == 6:
                    tile.set_special()

                self.__board[i][j] = tile

    def display_grid(self):
        for i in range(len(self.__board)):
            for j in range(len(self.__board[i])):
                tile = self.__board[i][j]
                if tile.is_occupied():
                    print("P", end="")
                elif tile.is_hole():
                    print("T", end="")
                elif tile.is_special():
                    print("S", end="")
                else:
                    print(".", end="")
            print()


if __name__ == "__main__":
    grid = HexGrid(1)
    if grid.initialise_level():
        if grid.get_grid():
            grid.initialise_board()
            grid.display_grid()