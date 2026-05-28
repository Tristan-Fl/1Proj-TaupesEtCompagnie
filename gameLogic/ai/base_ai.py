import random
from collections import Counter

class BaseAI:
    """
    Basic artificial intelligence for the game.

    Provides common behaviors for all levels of AI:
    random placement of pieces, choice of disk, and evaluation
    movements according to the level of difficulty.

    The level of difficulty affects the score assigned to the boxes
    special ("medium", "hard") and near the holes ("hard").

    Attributes:
        __player: The AI-controlled player.
        __board: The game board.
        __rules: The rules of the game, used to calculate possible moves.
        __disk_value: The value of the disc currently being played.
        __level (str): Difficulty level ("easy", "medium" or "hard").
        __gameManager: The game manager, used to find tiles by coordinates.
    """

    def __init__(self, level,game_manager):
        """
        Initializes the AI with its difficulty level and the game manager.

        Args:
            level (str): Difficulty level ("easy", "medium" or "difficult").
            game_manager: Instance of the game manager.
        """
        self.__player = None
        self.__board = None
        self.__rules = None
        self.__disk_value = None
        self.__level = level
        self.__gameManager = game_manager

    def init(self, board, player, rules, disk_value):
        """
        Initializes context variables before each game turn.

        Must be called at the beginning of each round to update
        the state of the board, the player, the rules, and the active disc.

        Args:
            board: The current game board.
            player: The AI-controlled player for this round.
            rules: The current game rules.
            disk_value: The value of the disk to play this turn.
        """
        self.__rules = rules
        self.__disk_value = disk_value
        self.__board = board
        self.__player = player

    def choose_placement_tile(self):
        """
        Randomly chooses a valid tile for the placement phase.

        A tile is valid if it is neither a hole nor a special box,
        nor already occupied by a pawn.

        Returns:
            Tile: A valid tile chosen at random,
            or None if no tiles are available.
        """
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
        """
        Randomly choose a hidden disc from the player’s list.

        Returns:
            int: The index of a hidden disk chosen at random,
            or None if all the disks are already revealed.
        """
        valid_indexes = []
        disks = self.__player.get_disk_list()
        for i, disk in enumerate(disks):
            if disk.is_hidden():
                valid_indexes.append(i)
        if not valid_indexes:
            return None
        return random.choice(valid_indexes)

    def evaluate_move(self, pawn, tile):
        """
        Calculates the score of a movement according to the target tile and the AI level.

        Scoring criteria:
            +10: the target tile is a hole.
            +5  : the tile is special (medium or hard level only).
            +2 : the tile is next to a hole ("hard" level only).
            -10: the current tile of the pawn is already a hole (defensive movement priority).

        Args:
            pawn: The piece to move.
            tile (Tile): The movement’s target tile.

        Returns:
            int: Score of the movement (the higher it is, the more interesting the move).
        """
        tiles_holes, far_tiles = self.get_tiles_close_to_hole()
        best_tile_holes = self.get_best_tiles_close_to_hole(tiles_holes)

        score = 0
        if tile.get_hole():
            score += 10000
        if tile.get_special() :
            score += 5
        if tile in tiles_holes and self.__level in ("medium", "hard"):
            score += 2
        if tile in far_tiles and self.__level == "hard":
            score += 1
        if tile in best_tile_holes and self.__level == "hard":
            score +=4
        if pawn.get_tile().get_hole():
            score -= 10
        return score

    def choose_best_pawn_and_tile_by_move(self):
        """
        Selects the target pawn and tile with the highest movement score.

        Go through all the player’s pieces and their possible movements,
        evaluates each move via evaluate_move() and returns the best combination.

        Returns:
            tuple[Pawn, Tile]: The best pawn and its target tile,
            or (None, None) if no movement is possible.
        """

        # Use -inf instead of an arbitrary value
        best_score = float("-inf")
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

    def get_tiles_close_to_hole(self):
        """
        Returns all tiles next to an unoccupied hole.

        Walk around the board and collect the direct neighbors of each one
        free hole, using get_neighbors().
        """
        close_tiles = []
        far_tiles = []
        for row in self.__board:
            for tile in row:
                if tile.get_hole() and not tile.is_occupied():
                    neighbors, far_neighbors = self.get_neighbors(tile)
                    for neighbor in neighbors:
                        close_tiles.append(neighbor)
                    for far_neighbor in far_neighbors:
                        far_tiles.append(far_neighbor)
        return close_tiles, far_tiles

    def get_neighbors(self, tile):
        """
        Returns the direct neighboring tiles of a given tile.

        Uses the six axial directions of the hexagonal grid
        and queries the game manager to find each neighbor from 1 and 2 distances.
        """
        q, r, s = tile.get_qrs()

        # Les six directions axiales d'une grille hexagonale
        directions = [
            (1, -1, 0),
            (1, 0, -1),
            (0, 1, -1),
            (-1, 1, 0),
            (-1, 0, 1),
            (0, -1, 1)]
        neighbors = []
        far_neighbor = []
        for dq, dr, ds in directions:
            for distance in [1,2]:
                neighbor = self.__gameManager.find_tile_by_coords(q + distance * dq, r + distance* dr, s + distance * ds)
                if neighbor and distance == 1:
                    neighbors.append(neighbor)
                elif neighbor and distance == 2 :
                    far_neighbor.append(neighbor)
        return neighbors, far_neighbor

    @staticmethod
    def get_best_tiles_close_to_hole(list_neighbor):
        """
        Filters tiles that appear at least twice in the list.

        A tile that is present several times is adjacent to several holes,
        which makes it a strategic priority.
        """
        counts = Counter(list_neighbor)
        return [tile for tile, count in counts.items() if count >= 2]