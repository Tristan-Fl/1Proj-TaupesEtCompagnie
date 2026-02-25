from player import Player
from board.tile import Tile
from disk import Disk
from core.disk_manager import DiskManager

inputPlayer = Tile(3,0,0)

def game_manager(i):
    player = Player(i)
    manager = DiskManager()
    manager.create_disk(player)
    player.set_pawn(inputPlayer)
    print(player.get_pawn())

game_manager(4)
