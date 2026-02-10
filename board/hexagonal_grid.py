from tile import Tile

class HexGrid:
    def __init__(self, level):
        self.__board = None
        self.__levelMap = level
        self.__map = map

    def initialise_level(self):
        if self.__levelMap ==1:
            self.__map = "map/map1.txt"
            return True
        elif self.__levelMap == 2:
            self.__map = "map/map2.txt"
            return True
        elif self.__levelMap == 3:
            self.__map = "map/map3.txt"
            return True
        elif self.__levelMap == 4:
            self.__map = "map/map4.txt"
            return True
        else :
            print("Problème initialation de map")
            return False

    def getGrid(self):
        myFile = open(self.__map, "r")
        lignes = myFile.readlines()
        l = [line.strip() for line in lignes]
        self.__board = [[int(c) for c in line if c.isdigit()] for line in l]
        return True

    def initialiseBoard(self):
        for i in range(len(self.__board)):
            for j in range(len(self.__board[i])):
                s = -i - j
                tile = Tile(i, j, s)
                tile.set_statue(self.__board[i][j])
                self.__board[i][j] = tile

#    def displayGrid(self):
#        for i in range(len(self.__board)):
#            for j in range(len(self.__board[i])):
#                statue = self.__board[i][j].get_statue()
#                if statue == 0:
#                    print(".", end="")
#                elif statue == 5:
#                    print("T", end="")
#                elif statue == 6:
#                    print("S", end="")
#                else:
#                    print(" ", end="")
#            print()

#if __name__ == "__main__":
#    grid = HexGrid(4)
#    if grid.initialise_level():
#        if grid.getGrid():
#            grid.initialiseBoard()
#            grid.displayGrid()
