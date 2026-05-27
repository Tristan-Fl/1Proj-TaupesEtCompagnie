class ActionRules:
    """
    Defines the rules for moving tokens on the hexagonal grid.

    Manages the calculation of possible movements from a tile, by keeping
    counting the value of the disc played, restricted spaces, holes
    and the number of players.

    Attributes:
        __board (list): The current game board.
        __player_count (int): Number of players in the game.
        __directions (list): The six hexagonal axial directions.
    """
    def __init__(self, board, player_count):
        """
        Initializes the rules with the board and the number of players.

        Args:
            board (list): The game board.
            player_count (int): Number of players.
        """
        self.__board = board
        self.__player_count = player_count

        # The six axial directions of a hexagonal grid
        self.__directions = [
            (+1, -1, 0), (+1, 0, -1), (0, +1, -1),
            (-1, +1, 0), (-1, 0, +1), (0, -1, +1)
        ]

    def get_tile(self,q,r,s):
        """
        Find and return the tile corresponding to the given axial coordinates.

        Args:
            q (int): Axial coordinate q.
            r (int): Axial coordinate r.
            s (int): Axial coordinate s.
        """
        for row in self.__board:
            for tile in row:
                if tile.get_qrs() == (q, r, s):
                    return tile
        return None

    def can_enter_hole(self, target_tile, crossed_restricted):
        """
        Vérifie si un pion est autorisé à entrer dans un trou.

        En mode 2 joueurs, un pion ne peut pas entrer dans un trou
        si son chemin a traversé une case restreinte.

        Args:
            target_tile (Tile): La tuile cible du mouvement.
            crossed_restricted (bool): True si le chemin a croisé une case restreinte.

        Returns:
            bool: True if entry into the hole is allowed, False otherwise.
        """
        if self.__player_count == 2:
            if target_tile.get_hole() and crossed_restricted:
                return False
        return True

    def possible_moves(self, start_tile, disk_value):
        """
       Calculates the list of all tiles accessible from a starting tile.

       For each hexagonal direction, move forward step by step at a distance
       equal to disk_value. A movement is invalid if the path exits from the board,
       crosses an occupied tile, or if entry into a hole is prohibited
       (restricted case crossed in 2-player mode and on the last board).

       Args:
           start_tile (Tile): The starting tile of the pawn.
           disk_value (int): Number of cells to go through (disc value played).

       Returns:
           list: List of reachable tiles. Empty if disk_value is 0
           or if no movement is possible.
       """
        q, r, s = start_tile.get_qrs()
        possible_tiles = []
        if disk_value == 0:
            return possible_tiles

        for dq, dr, ds in self.__directions:

            current_q = q
            current_r = r
            current_s = s

            valid = True
            next_tile = None
            # Indique si une case restreinte a été traversée
            crossed_restricted = False

            for step in range(disk_value):

                current_q += dq
                current_r += dr
                current_s += ds

                next_tile = self.get_tile(current_q, current_r, current_s)

                if next_tile is None:
                    # La trajectoire sort du plateau
                    valid = False
                    break

                if next_tile.is_occupied():
                    # Un pion bloque le chemin
                    valid = False
                    break

                if start_tile.is_restricted() or next_tile.is_restricted():
                    crossed_restricted = True

            if valid and self.can_enter_hole(next_tile, crossed_restricted):
                possible_tiles.append(next_tile)

        return possible_tiles

    def must_pass_turn(self, player, disk_value):
        """
        Determines whether the player is forced to skip his turn.

        A player must pass their turn if none of their pieces have
        a possible movement with the current disk value.

        Args:
            player: The player whose game possibilities are checked.
            disk_value (int): Value of the disk played this turn.

        Returns:
            bool: True if the player has to pass, False if he can play.
        """
        for pawn in player.get_pawn_list():
            tile = pawn.get_tile()
            if tile and self.possible_moves(tile, disk_value):
                return False
        return True

    @staticmethod
    def all_in_holes(player):
        """
        Check if all the pieces of a player are in holes.

        Used to detect if he can skip his turn.

        Args:
            player: The player whose pieces we check.

        Returns:
            bool: True if all pieces are on holes, False otherwise.
        """
        for pawn in player.get_pawn_list():
            tile = pawn.get_tile()
            if tile and not tile.get_hole():
                return False
        return True