class Tile:
    """
    Represents a hexagonal cell of the game board.

    Each tile is identified by its axial coordinates (q, r, s)
    with the constraint q + r + s = 0. It can contain a piece and
    have different states: hole, special case, or restricted case.

    Attributes:
        __q (int): Axial coordinate q.
        __r (int): Axial coordinate r.
        __s (int): Axial coordinate s.
        __pawn: Pion currently placed on the tuile, or None if empty.
        __hole (bool): True if the tuile is a hole (case inaccessible).
        __special (bool): True if the tile is a case bonus.
        __restricted (bool): True if the tuile is a restricted case.
    """

    def __init__(self,q,r,s):
        """
        Initializes a tile with its axial coordinates.

        Args:
            q (int): Axial coordinate q.
            r (int): Axial coordinate r.
            s (int): Axial coordinate s.
        """

        self.__q = q
        self.__r = r
        self.__s = s

        # Pawn present on the tile (None if empty)
        self.__pawn = None
        # True if the tile is a hole
        self.__hole = False
        # True if the tile is a special case
        self.__special = False
        # True if the tile is a restricted case
        self.__restricted = False

    # -- Coordinates --

    def set_qrs(self,q,r,s):
        """
        Changes the axial coordinates of the tile.
        """
        self.__q = q
        self.__r = r
        self.__s = s

    def get_qrs(self):
        """
        Returns the axial coordinates of the tile.
        """
        return self.__q,self.__r,self.__s

    # -- Pawn --

    def set_pawn(self,pawn):
        """
        Place a pawn on the tile.
        """
        self.__pawn = pawn

    def remove_pawn(self):
        """
        Remove the pawn on the tile.
        """
        self.__pawn = None

    def is_occupied(self):
        """
        Indicates whether the tile is occupied by a pawn.
        """
        return self.__pawn is not None

    def get_pawn(self):
        """
        Return the pawn on the tile.
        """
        return self.__pawn

    # -- Hole --

    def set_hole(self):
        """
        Mark the tile as a hole.
        """
        self.__hole = True

    def get_hole(self):
        """
        Indicates whether the tile is a hole.
        """
        return self.__hole

    def remove_hole(self):
        """
        Remove the hole status from the tile.
        """
        self.__hole = False

    # -- Special --

    def set_special(self):
        """
        Mark the tile as a special bonus box.
        """
        self.__special = True

    def get_special(self):
        """
        Indicates whether the tile is a special cell.
        """
        return self.__special

    def remove_special(self):
        """
        Removes special case status from tile.
        """
        self.__special = False

    # -- Restricted --

    def set_restricted(self):
        """
        Marks the tile as a restricted cell.
        """
        self.__restricted = True

    def is_restricted(self):
        """
        Indicates whether the tile is a restricted cell.
        """
        return self.__restricted