class Tile:
    def __init__(self,q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s

        self.__pawn = None
        self.__hole = False
        self.__special = False

    def set_qrs(self, q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s

    def get_qrs(self):
        return self.__q, self.__r, self.__s

    def set_pawn(self, pawn):
        self.__pawn = pawn

    def remove_pawn(self):
        self.__pawn = None

    def get_pawn(self):
        return self.__pawn

    def is_occupied(self):
        return self.__pawn is not None

    def get_hole(self):
        return self.__hole

    def set_hole(self):
        self.__hole = True

    def get_special(self):
        return self.__special

    def set_special(self):
        self.__special = True