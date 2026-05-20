import random
from gameLogic.disk import Disk

class DiskManager:
    def __init__(self, game_mode):
        self.__game_mode = game_mode

    # Prends les valeurs, les mélanges, et les assignent en crée des class Disk dans le Player
    def create_disk(self, player):
        values = []
        if self.__game_mode == "classic":
            values = [1, 2, 2, 3, 3, 4]
        elif self.__game_mode == "custom" :
            values = [random.randint(0, 5) for _ in range(6)]
        random.shuffle(values)
        for value in values:
            player.set_disk(Disk(value))


    # Applique la règle des disks
    def rulesDisk(self, player):
        total_hide_disk = len(self.get_hidden_disks(player))
        if total_hide_disk == 0 :
            self.reset_disks(player)

    # Regarde si tous les disks du joueur sont cachés
    @staticmethod
    def get_hidden_disks(player):
        hidden_disks = []
        for disk in player.get_disk_list():
            if disk.is_hidden():
                hidden_disks.append(disk)
        return hidden_disks


    # Reset tout les disks
    @staticmethod
    def reset_disks(player):
        disks = player.get_disk_list()
        for disk in disks:
            disk.hide()
        random.shuffle(disks)


    # Le joueur choisi une carte et celle-ci est retourné
    @staticmethod
    def pick_random_hidden_disk(player, index):
        disks = player.get_disk_list()
        if disks[index].is_hidden():
            disks[index].reveal()
            return disks[index]
        return None
