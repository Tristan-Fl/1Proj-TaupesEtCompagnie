class Pawn:
    """
    Represents a piece belonging to a player on the hexagonal grid.

    A pawn is linked to a tile at any time. During a move,
    he automatically removes himself from his old tile and registers
    on the news.

    Attributes:
        __player_id: Identifier of the player who owns the token.
        __tile: Tile on which the pawn is positioned,
            or None if it is not yet placed.
    """
    def __init__(self, player, tile = None):
        """
        Initializes a token with its owner and its starting tile.

        Args:
            player: Identifier of the player who owns the piece.
            tile: Initial tile of the pawn. None by default
                if the pawn is not yet placed on the board.
        """
        self.__player_id = player
        self.__tile = tile

    def get_player(self):
        """
        Returns the identifier of the player who owns the pawn.
        """
        return self.__player_id

    def get_tile(self):
        """
        Returns the tile on which the pawn is currently positioned.
        """
        return self.__tile

    def set_tile(self, new_position):
        """
        Move the pawn to a new tile.

        Remove the token from its old tile if it exists, update
        the tile, then save the piece on the new tile.

        Args:
            new_position: The destination tile, or None
                to remove the piece from the board without replacing it.
        """

        # Releases the old tile if the pawn was already placed
        if self.__tile is not None:
            self.__tile.remove_pawn()

        self.__tile = new_position

        # Save the token on the new tile
        if new_position:
            new_position.set_pawn(self)