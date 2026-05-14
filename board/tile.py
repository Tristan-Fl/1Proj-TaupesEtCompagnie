class Tile:
    def __init__(self,q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s

        # pions
        self.__pawn = None
        # trous
        self.__hole = False
        # bonus
        self.__special = False
        # restricted case
        self.__restricted = False

    # coord
    def set_qrs(self,q,r,s):
        self.__q = q
        self.__r = r
        self.__s = s

    def get_qrs(self):
        return self.__q,self.__r,self.__s

    # pawn
    def set_pawn(self,pawn):
        self.__pawn = pawn

    def remove_pawn(self):
        self.__pawn = None

    def is_occupied(self):
        return self.__pawn is not None

    def get_pawn(self):
        return self.__pawn

    # hole
    def set_hole(self):
        self.__hole = True

    def get_hole(self):
        return self.__hole

    def remove_hole(self):
        self.__hole = False

    # special
    def set_special(self):
        self.__special = True

    def get_special(self):
        return self.__special

    def remove_special(self):
        self.__special = False

    # restricted case
    def set_restricted(self):
        self.__restricted = True

    def is_restricted(self):
        return self.__restricted