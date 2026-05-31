class Player:
    """
    Represents a player in the game.

    Manages all the player’s pieces and disks, as well as
    its state (active or eliminated) and type (human or AI).

    Attributes:
        __id: Unique identifier of the player.
        __is_ai (bool): True if the player is AI controlled.
        __pawn_list (list): List of the player’s pieces still in play.
        __disk_list (list): A list of the player’s disks.
        __dead (bool): True if the player was eliminated from the game.
    """
    def __init__(self, idPlayer):
        """
        Initializes a player with their ID.

        The player is created active, human, without pawns or disks.

        Args:
            idPlayer: Unique identifier of the player.
        """
        self.__id = idPlayer
        self.__is_ai = False
        self.__pawn_list = []
        self.__disk_list = []
        self.__dead = False

    # -- Id --

    def get_id(self):
        """
        Returns the player’s unique identifier.
        """
        return self.__id

    # -- Pawn --

    def set_pawn(self, pawn):
        """
        Add a pawn to the player’s list.
        """
        self.__pawn_list.append(pawn)

    def remove_pawn(self, pawn):
        """
        Remove a token from the player’s list if it is present there.
        """
        if pawn in self.__pawn_list:
            self.__pawn_list.remove(pawn)

    def clear_pawns(self):
        """
        Completely empties the player’s list of pawns.
        """
        self.__pawn_list = []

    def get_pawn_list(self):
        """
        Returns the list of the player’s pawns.
        """
        return self.__pawn_list

    # -- Disk --

    def set_disk(self, disk):
        """
        Add a disk to the player list.
        """
        self.__disk_list.append(disk)

    def get_disk_list(self):
        """
        Returns the player’s list of disks.
        """
        return self.__disk_list

    def clear_disks(self):
        """
        Completely empties the player’s list of disks.
        """
        self.__disk_list.clear()

    # -- Elimination --

    def is_eliminated(self):
        """
        Indicates whether the player has been eliminated from the game.
        """
        return self.__dead

    def eliminate(self):
        """
        Eliminates the player immediately, regardless of their condition.
        """
        self.__dead = True

    def check_elimination(self):
        """
        Automatically eliminates the player if he has no pawns left.
        """
        if len(self.__pawn_list) == 0:
            self.__dead = True

    # -- AI --

    def set_is_ai(self):
        """
        Mark the player as AI-controlled.
        """
        self.__is_ai = True

    def get_is_ai(self):
        """
        Indicates whether the player is AI-controlled.
        """
        return self.__is_ai