class Pawn:
    def __init__(self, player, tile=None):
        self.__player = player
        self.__tile = None

        if tile:
            self.set_tile(tile)

    def get_player(self):
        return self.__player

    def get_tile(self):
        return self.__tile

    def set_tile(self, new_tile):
        if self.__tile:
            self.__tile.remove_pawn()

        self.__tile = new_tile

        if new_tile:
            new_tile.set_pawn(self)

    def remove_from_board(self):
        if self.__tile:
            self.__tile.remove_pawn()
            self.__tile = None
