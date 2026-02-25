from game.core.action_rules import ActionRules

class GameState:

    def __init__(self, players, board):
        self.__players = players
        self.__current_index = 0
        self.__state = "PLACEMENT"
        self.__disk_value = None
        self.__selected_pawn = None
        self.__rules = ActionRules(board)
        self.__grid = board

    def get_current_player(self):
        return self.__players[self.__current_index]

    def get_state(self):
        return self.__state

    def get_disk_value(self):
        return self.__disk_value

    def get_selected_pawn(self):
        return self.__selected_pawn

    def next_player(self):
        self.__current_index = (self.__current_index + 1) % len(self.__players)
        self.__disk_value = None
        self.__selected_pawn = None
        self.__state = "WAIT_DISK"

    def place_pawn(self, pawn, tile):
        if self.__state != "PLACEMENT":
            return False

        if tile.get_hole():
            return False

        if tile.get_special():
            return False

        if tile.is_occupied():
            return False

        tile.set_pawn(pawn)
        pawn.set_tile(tile)
        self.get_current_player().set_pawn(pawn)

        # Passage au joueur suivant
        self.__current_index = (self.__current_index + 1) % len(self.__players)

        if self.all_pawns_placed():
            self.__state = "WAIT_DISK"
        return True

    def all_pawns_placed(self):
        number_players = len(self.__players)

        if number_players == 2:
            required = 10
        elif number_players == 3:
            required = 7
        else:
            required = 6

        for player in self.__players:
            if len(player.get_pawn_list()) < required:
                return False

        return True

    def choice_disk(self):
        if self.__state != "WAIT_DISK":
            return None

        player = self.get_current_player()
        self.__disk_value = player.pick_random_hidden_disk()

        if self.__rules.can_pass_turn(player, self.__disk_value):
            self.__state = "END_TURN"
        else:
            self.__state = "SELECT_PAWN"
        return self.__disk_value

    def select_pawn(self, pawn):
        if self.__state != "SELECT_PAWN":
            return False

        if self.__rules.selectPawn(pawn, self.get_current_player(), self.__disk_value):
            self.__selected_pawn = pawn
            self.__state = "MOVE"
            return True

        return False

    def move_pawn(self, destination_tile):
        if self.__state != "MOVE":
            return False

        possible_tiles = self.__rules.possible_moves(self.__selected_pawn.get_tile(), self.__disk_value)
        if destination_tile not in possible_tiles:
            return False

        old_tile = self.__selected_pawn.get_tile()
        old_tile.remove_pawn()
        destination_tile.set_pawn(self.__selected_pawn)
        self.__selected_pawn.set_tile(destination_tile)

        if  self.check_plateau_completion():
            self.__state = "GRID_OVER"
        else:
            self.__state = "END_TURN"
        return True

    def end_turn(self):
        if self.__state != "END_TURN":
            return False
        self.next_player()
        self.__phase = "WAIT_DISK"
        return True

    def change_plateau(self):
        if self.__state != "GRID_OVER":
            return False

        level = self.__grid.get_level()

        new_level = level + 1
        self.__grid.set_level(new_level)

        if self.__grid.get_level() == 5:
            self.__state = "GAME_OVER"
        elif self.__grid.initialise_level():
            self.__grid.get_grid()
            self.__grid.initialise_board()
            self.__state = "WAIT_DISK"
            return True

        return False

    def winner(self):
        if self.__state != "GAME_OVER":
            return None

        winner = None
        if self.__rules.check_plateau_completion():
                winner = self.get_current_player()
        return winner