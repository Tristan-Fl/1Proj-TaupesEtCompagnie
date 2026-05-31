class Disk:
    """
    Represents a movement disc belonging to a player.

    A disk has a value that determines the number of cells
    that a pawn can move during a turn. It can be hidden
    (not yet played) or revealed (already used this cycle).

    Attributes:
        _value (int): Disk value (number of move cells).
        __hide (bool): True if the disk is hidden, False if it is revealed.
    """
    def __init__(self, value):
        """
        Initializes a disk with its value, hidden by default.

        Args:
            value (int): Disk value (number of move cells).
        """
        self.__value = value
        self.__hide = True

    def get_value(self):
        """
        Returns the value of the disk.
        """
        return self.__value

    def hide(self):
        """
        Returns the disk to hidden state (during a reset of the cycle).
        """
        self.__hide = True

    def reveal(self):
        """
        Reveals the disc to indicate that it has been played this cycle.
        """
        self.__hide = False

    def is_hidden(self):
        """
        Indicates whether the disk is still hidden.
        """
        return self.__hide