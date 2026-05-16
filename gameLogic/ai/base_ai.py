import random
class BaseAI:
    def __init__(self):
        self.__player = None
        self.__board = None
        self.__rules = None
        self.__disk_value = None


    def init(self, board, player, rules, disk_value):
        self.__rules = rules
        self.__disk_value = disk_value
        self.__board = board
        self.__player = player

    def choose_placement_tile(self):
        valid_tiles = []
        for row in self.__board:
            for tile in row:
                if (
                    not tile.get_hole()
                    and not tile.get_special()
                    and not tile.is_occupied()
                ):
                    valid_tiles.append(tile)
        if not valid_tiles:
            return None
        return random.choice(valid_tiles)

    def choose_disk(self):
        valid_indexes = []
        disks = self.__player.get_disk_list()
        for i, disk in enumerate(disks):
            if disk.is_hidden():
                valid_indexes.append(i)
        if not valid_indexes:
            return None
        return random.choice(valid_indexes)

    def choose_pawn(self):
        valid_pawns = []
        for pawn in self.__player.get_pawn_list():
            moves = self.__rules.possible_moves(pawn.get_tile(),self.__disk_value)
            if moves:
                valid_pawns.append(pawn)
        if not valid_pawns:
            return None
        return random.choice(valid_pawns)

    def choose_move_tile(self, pawn):
        possible_tiles = self.__rules.possible_moves(pawn.get_tile(),self.__disk_value)
        if not possible_tiles:
            return None
        return random.choice(possible_tiles)
