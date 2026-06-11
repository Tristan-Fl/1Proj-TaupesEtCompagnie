import random
from gameLogic.disk import Disk

class DiskManager:
    """
    Manages the creation, distribution and rules of game discs.

    Each player has a list of discs whose values determine
    the number of squares a token can move through. In custom mode, the values
    are drawn randomly once and shared among all players.

    Attributes:
        __game_mode (str): Game mode ("classic" or "custom").
        __disk_list_ramdom (list): Random values generated in mode
            "custom", None as long as they have not yet been drawn.
    """
    def __init__(self, game_mode):
        """
        Initializes the disk manager with game mode.

        Args:
            game_mode (str): Game mode ("classic" or "custom").
        """
        self.__game_mode = game_mode
        # Generated on first creation in custom mode
        self.__disk_list_ramdom = None

    def create_disk(self, player):
        """
        Create the disks of a player and assign them to him.

        In "classic" mode, the values are fixed: [1, 2, 2, 3, 3, 4].
        In "custom" mode, six values are drawn randomly from
        [0, 1, 1, 2, 2, 3, 3, 4, 4, 5] and sorted for the "placement" display. This draw is made
        once and reused for all players.

        Args:
            player: The player to which the discs will be assigned.
        """
        if self.__game_mode == "classic":
            values = [1, 2, 2, 3, 3, 4]
        elif self.__game_mode == "custom":
            # Generate the random values only once for the whole game
            if self.__disk_list_ramdom is None:
                self.__disk_list_ramdom = sorted(random.sample([0, 1, 1, 2, 2, 3, 3, 4, 4, 5], 6))
            values = self.__disk_list_ramdom
        else:
            values = [1, 2, 2, 3, 3, 4]

        for value in values:
            player.set_disk(Disk(value))

    def rulesDisk(self, player):
        """
        Applies the rule for renewing disks for a player.

        If the player no longer has any hidden disks (all revealed),
        All his disks are reset and mixed up.

        Args:
            player: The player whose disks are checked and renewed.
        """
        total_hide_disk = len(self.get_hidden_disks(player))
        if total_hide_disk == 0 :
            self.reset_disks(player)

    @staticmethod
    def get_hidden_disks(player):
        """
        Returns the list of disks still hidden from the player.

        Args:
            player: The player whose discs are inspected.

        Returns:
            list: List of disks with hidden state.
        """
        hidden_disks = []
        for disk in player.get_disk_list():
            if disk.is_hidden():
                hidden_disks.append(disk)
        return hidden_disks

    @staticmethod
    def reset_disks(player):
        """
        Make all player’s disks hidden and shuffle them randomly.

        Called automatically by rulesDisk() when all disks have been revealed.

        Args:
            player: The player whose disks are reset.
        """
        disks = player.get_disk_list()

        for disk in disks:
            disk.hide()

        if player.get_id() == 0:
            ordre_voulu = [4, 2, 3, 1, 3, 2]
        else:
            ordre_voulu = [1, 3, 2, 4, 2, 3]

        new_order = []

        for value in ordre_voulu:
            for disk in disks:
                if disk.get_value() == value and disk not in new_order:
                    new_order.append(disk)
                    break

        disks[:] = new_order

    @staticmethod
    def pick_random_hidden_disk(player, index):
        """
        Reveal and return the disc to the given index if it is still hidden.

        Args:
            player: The player whose disc you pick.
            index (int): Index of the disc in the player list.

        Returns:
            Disk: The disk revealed if it was hidden, None otherwise.
        """
        disks = player.get_disk_list()
        if disks[index].is_hidden():
            disks[index].reveal()
            return disks[index]
        return None
