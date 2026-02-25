import random
from game.disk import Disk

class DiskManager:

    def create_disk(self, player):
        values = [1, 2, 2, 3, 3, 4]
        random.shuffle(values)

        for value in values:
            player.set_disk(Disk(value))

    def get_hidden_disks(self, player):
        hidden_disks = []

        for disk in player.get_disk_list():
            if disk.is_hidden():
                hidden_disks.append(disk)

        if not hidden_disks:
            self.reset_disks(player)

            hidden_disks = []
            for disk in player.get_disk_list():
                if disk.is_hidden():
                    hidden_disks.append(disk)

        return hidden_disks

    def reset_disks(self, player):
        disks = player.get_disk_list()

        for disk in disks:
            disk.hide()

        random.shuffle(disks)

    def pick_random_hidden_disk(self, player):
        hidden_disks = self.get_hidden_disks(player)

        if hidden_disks:
            disk = random.choice(hidden_disks)
            disk.reveal()
            return disk.get_value()

        return None
