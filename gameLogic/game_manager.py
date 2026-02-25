from board.hexagonal_grid import HexGrid
from gameLogic.core.disk_manager import DiskManager
from gameLogic.player import Player
from gameLogic.core.action_rules import ActionRules

class GameManager:
    def __init__(self, board: HexGrid, state):
        self.__board = board
        self.__players = []
        self.__current_player_index = 0

        self.__disk_manager = DiskManager()
        self.__current_disk_value = None

        self.__state = state

        self.__rules = ActionRules(self.__board)

    # Initialisation des joueurs
    def init_players(self, n_players):
        for i in range(n_players):
            player = Player(i)
            self.__disk_manager.create_disk(player)
            self.__players.append(player)
        self.__state.set_players(self.__players)

    # Phase de placement
    def place_pawn(self, pawn, tile):
        if self.__state.get_phase() != "PLACEMENT":
            return False

        if tile.get_hole() or tile.get_special() or tile.is_occupied():
            return False

        tile.set_pawn(pawn)
        pawn.set_tile(tile)

        player = self.__state.get_current_player()
        player.add_pawn(pawn)

        # Joueur suivant
        self.__state.next_player()

        if self._all_pawns_placed():
            self.__state.set_phase("WAIT_DISK")

        return True

    def _all_pawns_placed(self):
        n = len(self.__state.get_players())

        if n == 2:
            required = 10
        elif n == 3:
            required = 7
        else:
            required = 6

        for player in self.__state.get_players():
            if len(player.get_pawn_list()) < required:
                return False
        return True

    # Phase de disque
    def pick_disk(self):
        if self.__state.get_phase() != "WAIT_DISK":
            return None

        player = self.__state.get_current_player()
        disk = player.pick_random_hidden_disk()
        if not disk:
            return None

        value = disk.get_value()
        self.__state.set_disk_value(value)

        if self.__rules.can_pass_turn(player, value, self.__state.get_phase()):
            self.__state.set_phase("END_TURN")
        else:
            self.__state.set_phase("SELECT_PAWN")

        return value

    # Sélection d’un pion
    def select_pawn(self, pawn):
        if self.__state.get_phase() != "SELECT_PAWN":
            return False

        player = self.__state.get_current_player()
        if pawn.get_player() != player:
            return False

        moves = self.__rules.possible_moves(pawn.get_tile(), self.__state.get_disk_value())
        if not moves:
            return False

        self.__state.set_selected_pawn(pawn)
        self.__state.set_phase("MOVE")
        return True

    # Mouvement du pion
    def move_pawn(self, destination_tile):
        if self.__state.get_phase() != "MOVE":
            return False

        pawn = self.__state.get_selected_pawn()
        possible_tiles = self.__rules.possible_moves(pawn.get_tile(), self.__state.get_disk_value())

        if destination_tile not in possible_tiles:
            return False

        # Déplacement
        old_tile = pawn.get_tile()
        old_tile.remove_pawn()

        destination_tile.set_pawn(pawn)
        pawn.set_tile(destination_tile)

        # Vérification fin de plateau
        if self.__rules.check_plateau_completion():
            self.__state.set_phase("GRID_OVER")
        else:
            self.__state.set_phase("END_TURN")

        return True

    # Fin de tour
    def end_turn(self):
        if self.__state.get_phase() != "END_TURN":
            return False

        self.__state.next_player()
        self.__state.set_phase("WAIT_DISK")
        return True

    # Changement de plateau
    def change_grid(self):
        if self.__state.get_phase() != "GRID_OVER":
            return False

        level = self.__state.get_board().get_level()
        self.__state.get_board().set_level(level + 1)

        if self.__state.get_board().get_level() == 5:
            self.__state.set_phase("GAME_OVER")
            self.compute_winner()
            return True

        self.__state.get_board().initialise_level()
        self.__state.get_board().get_grid()
        self.__state.get_board().initialise_board()

        self.__state.set_phase("WAIT_DISK")
        return True

    # Calcul du gagnant
    def compute_winner(self):
        alive_players = [p for p in self.__state.get_players() if len(p.get_pawn_list()) > 0]

        if alive_players:
            winner = alive_players[0]
            self.__state.set_winner(winner)

        self.__state.set_game_over(True)