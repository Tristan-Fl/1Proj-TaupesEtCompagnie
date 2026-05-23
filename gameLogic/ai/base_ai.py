import random

class BaseAI:
    def __init__(self, level,game_manager):
        self.__player = None
        self.__board = None
        self.__rules = None
        self.__disk_value = None
        self.__level = level
        self.__gameManager = game_manager

# initialization of temporal variables
    def init(self, board, player, rules, disk_value):
        self.__rules = rules
        self.__disk_value = disk_value
        self.__board = board
        self.__player = player

#choose a random tile to put the pawn in PLACEMENT phase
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

#choose a random disk in DISK phase
    def choose_disk(self):
        valid_indexes = []
        disks = self.__player.get_disk_list()
        for i, disk in enumerate(disks):
            if disk.is_hidden():
                valid_indexes.append(i)
        if not valid_indexes:
            return None
        return random.choice(valid_indexes)

#a function that return the tile closes to hole
    def get_tiles_close_to_hole(self):
        close_tiles = set()
        for row in self.__board:
            for tile in row:
                if tile.get_hole() and not tile.is_occupied():
                    for neighbor in self.get_neighbors(tile):
                        close_tiles.add(neighbor)
        return close_tiles

#a function that is use in get_tiles_close_to_hole to get the tiles close to a hole, this will browse all the closes position
    # of the parameter tile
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

#this will return the list of the tiles appearing the most
    @staticmethod
    def get_duplicate_tiles(tiles):
        seen = set()
        duplicates = set()
        for tile in tiles:
            if tile in seen:
                duplicates.add(tile)
            else:
                seen.add(tile)

        return list(duplicates)

#this is the function that evaluate every move
    def evaluate_move(self, pawn, tile):
        tiles_holes = self.get_tiles_close_to_hole()
        score = 0
        if tile.get_hole():
            score += 10
        if tile.get_special() and self.__level in ("medium", "hard"):
            score += 5
        if tile in tiles_holes and self.__level == "hard":
            score += 2
        if pawn.get_tile().get_hole():
            score -= 10
        return score

#this function is choosing the best move that every pawn can make and then choose the best pawn by moove
    def choose_best_pawn_and_tile_by_move(self):
        best_score = -99999999999999
        best_pawn = None
        best_tile = None

        for pawn in self.__player.get_pawn_list():
            moves = self.__rules.possible_moves(pawn.get_tile(), self.__disk_value)

            for tile in moves:
                score = self.evaluate_move(pawn, tile)

                if score > best_score:
                    best_score = score
                    best_pawn = pawn
                    best_tile = tile
        if not best_pawn and not best_tile :
            return None,None

        return best_pawn, best_tile