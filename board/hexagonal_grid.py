from board.tile import Tile

class HexGrid:
    def __init__(self, level):
        self.__board = None
        self.__levelMap = level
        self.__map = ""

    def initialise_level(self):
        if self.__levelMap ==1:
            self.__map = "../../board/map/map1.txt"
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
        else :
            print("Problème initialation de map")
            return False

    def get_board(self):
        return self.__board

    def get_grid(self):
        myFile = open(self.__map, "r")
        lignes = myFile.readlines()
        l = [line.strip() for line in lignes]
        self.__board = [[int(c) for c in line if c.isdigit()] for line in l]
        return True

    def initialise_board(self):
        rows = len(self.__board)
        for i in range(rows):
            cols = len(self.__board[i])
            for j in range(cols):
                q, r = j, i
                s = -q - r

                tile = Tile(q, r, s)
                tile.set_value(self.__board[i][j])
                self.__board[i][j] = tile

    def display_grid(self):
        for i in range(len(self.__board)):
            for j in range(len(self.__board[i])):
                value = self.__board[i][j].get_value()
                if value == 0:
                    print(".", end="")
                elif value == 5:
                    self.__board[i][j].set_hole()
                    print("T", end="")
                elif value == 6:
                    self.__board[i][j].set_special()
                    print("S", end="")
                else:
                    print(" ", end="")
            print()

if __name__ == "__main__":
    grid = HexGrid(1)
    if grid.initialise_level():
        if grid.get_grid():
            grid.initialise_board()
            grid.display_grid()
