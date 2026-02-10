class Pawn:
    def __init__(self, player, tile):
        self.__player = player
        self.__tile = tile

    def get_player(self):
        return self.__player

    def get_tile(self):
        return self.__tile

    def set_tile(self, new_tile):
        self.__tile = new_tile
