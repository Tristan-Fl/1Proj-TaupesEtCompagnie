class GameState:
    def __init__(self, board):
        self.__players = []
        self.__board = board

        self.__current_index = 0
        self.__phase = "PLACEMENT"

        self.__disk_value = None
        self.__selected_pawn = None

        self.__game_over = False
        self.__winner = None


    # getters / setters
    def get_current_player(self):
        return self.__players[self.__current_index]

    def get_phase(self):
        return self.__phase

    def set_phase(self, phase):
        self.__phase = phase

    def set_players(self, player):
        self.__players.append(player)

    def next_player(self):
        self.__current_index = (self.__current_index + 1) % len(self.__players)
        self.__disk_value = None
        self.__selected_pawn = None