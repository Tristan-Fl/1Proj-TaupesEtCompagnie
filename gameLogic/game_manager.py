from board.hexagonal_grid import HexGrid
from gameLogic.core.disk_manager import DiskManager
from gameLogic.player import Player
from gameLogic.core.action_rules import ActionRules
from gameLogic.pawn import Pawn
from board.tile import Tile

import random


class GameManager:

    def __init__(self, board: HexGrid):
        self.__hexGrid = board
        self.__board = board.get_board()
        self.__players = []
        self.__current_player_index = 0

        self.__disk_manager = DiskManager()
        self.__disk_see = 1
        self.__rules = ActionRules(self.__board)

        self.__phase = "PLACEMENT"
        self.__disk_value = None
        self.__selected_pawn = None

        self.__game_over = False
        self.__winner = None

        self.__disk_value = None
        self.__current_disk = None
        self.__skipped = False

    def init_players(self, n_players):
        for i in range(n_players):
            player = Player(i)
            self.__disk_manager.create_disk(player)
            self.__players.append(player)

    def get_board(self):
        return self.__board

    def get_phase(self):
        return self.__phase

    def set_phase(self, phase):
        self.__phase = phase

    def get_current_player(self):
        return self.__players[self.__current_player_index]

    def get_disk_value(self):
        return self.__disk_value

    def get_selected_pawn(self):
        return self.__selected_pawn

    def set_selected_pawn(self, pawn):
        self.__selected_pawn = pawn

    def is_game_over(self):
        return self.__game_over

    def get_winner(self):
        return self.__winner

    def next_player(self):
        if self.__skipped and self.__current_disk is not None:
            self.cancel_disk()
        self.__skipped = False
        self.__current_player_index = (self.__current_player_index + 1) % len(self.__players)
        self.__disk_value = None
        self.__current_disk = None
        self.__selected_pawn = None
        self.check_and_reset(self.get_current_player())

    def place_pawn(self, tile):
        pawn = Pawn(self.__current_player_index, tile)
        if self.__phase != "PLACEMENT":
            return False
        if tile is None:
            return False
        if tile.get_hole() or tile.get_special() or tile.is_occupied():
            return False

        tile.set_pawn(pawn)
        self.get_current_player().set_pawn(pawn)

        if self.all_pawns_placed():
            self.next_player()
            self.__phase = "WAIT_DISK"
        else:
            self.next_player()

        return True

    def all_pawns_placed(self):
        n = len(self.__players)
        if n == 2:
            required = 10
        elif n == 3:
            required = 1
        else:
            required = 6

        for player in self.__players:
            if len(player.get_pawn_list()) < required:
                return False
        return True

    def pick_disk(self, index):
        if self.__phase != "WAIT_DISK":
            return None

        player = self.get_current_player()
        disk = self.__disk_manager.pick_random_hidden_disk(player, index)

        if not disk:
            return None

        self.__current_disk = disk
        self.__disk_value = disk.get_value()

        if self.__rules.can_pass_turn(player, self.__disk_value):
            self.__phase = "SELECT_PAWN"
            self.__skipped = True
        else:
            self.__phase = "SELECT_PAWN"
            self.__skipped = False

        return self.__disk_value

    def check_and_reset(self, player):
        hidden_disks = [d for d in player.get_disk_list() if d.is_hidden()]
        if not hidden_disks:
            self.__disk_manager.reset_disks(player)

    def reset_to_select(self):
        self.__phase = "SELECT_PAWN"
        self.__selected_pawn = None

    def select_pawn(self, pawn):
        if self.__phase != "SELECT_PAWN":
            return False
        if pawn.get_player() != self.get_current_player().get_id():
            return False
        moves = self.__rules.possible_moves(pawn.get_tile(), self.__disk_value)
        if not moves:
            return False
        self.__selected_pawn = pawn
        self.__phase = "MOVE"
        return True

    def move_pawn(self, destination_tile):
        if self.__phase != "MOVE":
            return False

        pawn = self.__selected_pawn
        possible_tiles = self.__rules.possible_moves(pawn.get_tile(), self.__disk_value)

        if destination_tile not in possible_tiles:
            return False

        old_tile = pawn.get_tile()
        old_tile.remove_pawn()
        destination_tile.set_pawn(pawn)
        pawn.set_tile(destination_tile)

        if self.check_plateau_completion():
            self.__phase = "GRID_OVER"
        else:
            self.__phase = "END_TURN"

        return True

    def end_turn(self):
        if self.__phase != "END_TURN":
            return False
        self.next_player()
        self.__phase = "WAIT_DISK"
        return True

    def cancel_disk(self):
        if self.__current_disk is not None:
            self.__current_disk.hide()
            self.__current_disk = None

    def change_grid(self):
        if self.__phase != "GRID_OVER":
            return False

        level = self.__hexGrid.get_level()
        self.__hexGrid.set_level(level + 1)

        if self.__hexGrid.get_level() == 5:
            self.__phase = "GAME_OVER"
            self.compute_winner()
            return True

        self.__hexGrid.initialise_level()
        self.__hexGrid.get_grid()
        self.__hexGrid.initialise_board()
        self.__phase = "WAIT_DISK"
        return True

    #   Vérifie si tous les trous sont remplies
    def check_plateau_completion(self):
        for row in self.__board:
            for tile in row:
                if tile.get_hole():
                    if not tile.is_occupied():
                        return False

        for player in self.__players:
            pawns_to_remove = [p for p in player.get_pawn_list() if not p.get_tile().get_hole()]
            for pawn in pawns_to_remove:
                pawn.get_tile().remove_pawn()
                player.remove_pawn(pawn)
            if len(player.get_pawn_list()) == 0:
                player.check_elimination()

        return True


    def compute_winner(self):
        alive_players = [p for p in self.__players if len(p.get_pawn_list()) > 0]
        if alive_players:
            self.__winner = alive_players[0]
        self.__game_over = True
        print("Game Finish")