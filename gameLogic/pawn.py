class Pawn:
    def __init__(self, player, tile = None):
        self.__player_id = player
        self.__tile = tile

    # player
    def get_player(self):
        return self.__player_id

    # tile
    def get_tile(self):
        return self.__tile

    def set_tile(self, new_position):
        if self.__tile is not None:
            self.__tile.remove_pawn()

        self.__tile = new_position

        if new_position:
            new_position.set_pawn(self)

    def remove_pawn_from_board(self):
        if self.__tile is not None:
            self.__tile.remove_pawn()
            self.__tile = None
