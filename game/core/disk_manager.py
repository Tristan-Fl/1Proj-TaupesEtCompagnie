import random
from game.disk import Disk

class DiskManager:
    def create_disk(self, player):
        list = [1,2,2,3,3,4]
        random.shuffle(list)

        for i in list:
            player.set_diskList(Disk(list[i]))

    def choice_disk(self, player):
        hidden_disk = []
        for i in player.get_diskList():
            if Disk(i).get_hide():
                hidden_disk.append(Disk(i).get_value())

        if not hidden_disk:
            self.reset_disk(player)

    def reset_disk(self, player):
        for i in player.get_disk():
            Disk.set_hide()

        random.shuffle(player.get_disk())




