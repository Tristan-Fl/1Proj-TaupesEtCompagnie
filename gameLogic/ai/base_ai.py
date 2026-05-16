import random

class BaseAI:
    def __init__(self, level,game_manager):
        self.__player = None
        self.__board = None
        self.__rules = None
        self.__disk_value = None
        self.__level = level
        self.__gameManager = game_manager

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
        normal_pawns = []
        hole_pawns = []
        for pawn in self.__player.get_pawn_list():
            moves = self.__rules.possible_moves(pawn.get_tile(),self.__disk_value)
            if pawn.get_tile().get_hole():
                hole_pawns.append(pawn)
            else:
                normal_pawns.append(pawn)
        if normal_pawns:
            return random.choice(normal_pawns)
        else:
            return random.choice(hole_pawns)

    def choose_move_tile(self, pawn):
        possible_tiles = self.__rules.possible_moves(pawn.get_tile(),self.__disk_value)
        if not possible_tiles:
            return None
        for tile in possible_tiles:
            if tile.get_hole():
                return tile
        if self.__level in ("medium", "hard"):
            for tile in possible_tiles:
                if tile.get_special():
                    return tile
            if self.__rules.must_pass_turn(self.__player, self.__disk_value):
                self.__gameManager.pass_turn()
                return None
        if self.__level == "hard":
            duplicates = self.get_duplicate_tiles(
                self.get_tiles_close_to_hole()
            )
            good_tiles = [tile for tile in possible_tiles if tile in duplicates]
            if good_tiles:
                return random.choice(good_tiles)
        return random.choice(possible_tiles)

    def get_tiles_close_to_hole(self):
        close_tiles = set()
        for row in self.__board:
            for tile in row:
                if tile.get_hole() and not tile.is_occupied():
                    for neighbor in self.get_neighbors(tile):
                        close_tiles.add(neighbor)
        return close_tiles

    def get_neighbors(self, tile):
        q, r, s = tile.get_qrs()
        directions = [
            (1, -1, 0),
            (1, 0, -1),
            (0, 1, -1),
            (-1, 1, 0),
            (-1, 0, 1),
            (0, -1, 1)]
        neighbors = []
        for dq, dr, ds in directions:
            neighbor = self.__gameManager.find_tile_by_coords(q + dq, r + dr, s + ds)
            if neighbor:
                neighbors.append(neighbor)
        return neighbors

    def get_duplicate_tiles(self, tiles):
        seen = set()
        duplicates = set()
        for tile in tiles:
            if tile in seen:
                duplicates.add(tile)
            else:
                seen.add(tile)

        return list(duplicates)
