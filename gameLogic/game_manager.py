from board.hexagonal_grid import HexGrid
from gameLogic.core.disk_manager import DiskManager
from gameLogic.player import Player
from gameLogic.core.action_rules import ActionRules
from gameLogic.pawn import Pawn
from gameLogic.ai.base_ai import BaseAI
import time

class GameManager:
    def __init__(self, game_mode, n_players, n_boards, version, level):
        self.__hexGrid = HexGrid(game_mode,n_boards)
        self.__board = None
        self.__n_players = n_players
        self.__players = []
        self.__current_player_index = 0
        self.__game_mode = game_mode
        self.__n_boards = n_boards
        self.__version = version

        self.__ai = BaseAI( level, self)
        self.__ai_best_move = None
        self.__ai_best_pawn = None

        self.__disk_manager = DiskManager(game_mode)
        self.__disk_see = 1
        self.__rules = None

        self.__phase = "PLACEMENT"

        self.__selected_pawn = None
        self.__selected_tile = None

        self.__special_case = False

        self.__game_over = False
        self.__winner = None

        self.__disk_value = None
        self.__current_disk = None
        self.__return_disk = False

        self.init_board()
        self.init_players()

    def init_board(self):
        self.__board = self.__hexGrid.initialisationComplete()

    def init_players(self):
        print(self.__version)
        for i in range(self.__n_players):
            if self.__version == "ai":
                if i == 0:
                    player = Player(i)
                else:
                    player = Player(i)
                    player.set_is_ai()
            else:
                player = Player(i)
            self.__disk_manager.create_disk(player)
            self.__players.append(player)
        self.__rules = ActionRules(self.__board, self.__n_players)

#----------------------------------------------------process phase------------------------------------------------------#

    def place_pawn(self, tile):
        if self.get_current_player().is_eliminated():
            return False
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
            for player in self.__players:
                self.__disk_manager.reset_disks(player)
            self.next_player()
            self.__phase = "WAIT_DISK"
        else:
            self.next_player()

        return True

    def pick_disk(self, index):
        if self.__phase != "WAIT_DISK":
            return None

        player = self.get_current_player()
        if player.is_eliminated():
            return None

        disk = self.__disk_manager.pick_random_hidden_disk(player, index)
        if not disk:
            return None

        self.__current_disk = disk
        self.__disk_value = disk.get_value()
        self.__phase = "SELECT_PAWN"

        return self.__disk_value

    def select_pawn(self, pawn):
        if self.__phase != "SELECT_PAWN":
            return False
        if self.get_current_player().is_eliminated():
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


    def change_grid(self):
        if self.__phase != "GRID_OVER":
            return False
        pawn_positions = []
        for player in self.__players:
            for pawn in player.get_pawn_list():
                tile = pawn.get_tile()
                if tile:
                    q, r, s = tile.get_qrs()
                    pawn_positions.append((pawn, (q, r, s)))

        level = self.__hexGrid.get_level()
        self.__hexGrid.set_level(level + 1)

        if self.__hexGrid.get_level() > self.__n_boards :
            self.__phase = "GAME_OVER"
            self.compute_winner()
            return True

        self.__hexGrid.initialisationComplete()
        self.__board = self.__hexGrid.get_board()

        for pawn, (q, r, s) in pawn_positions:
            new_tile = self.find_tile_by_coords(q, r, s)
            if new_tile:
                new_tile.set_pawn(pawn)
                pawn.set_tile(new_tile)

        self.next_player()
        self.__rules = ActionRules(self.__board, self.__n_players)
        self.__phase = "WAIT_DISK"
        self.compute_winner()
        return True

    def compute_winner(self):
        alive_players = [p for p in self.__players if len(p.get_pawn_list()) > 0]
        if len(alive_players) == 1:
            self.__phase = "GAME_OVER"
            self.__winner = alive_players[0]
            self.__game_over = True

    def reload_grid_for_level(self, level):
        if level is None:
            return
        max_level = self.__n_boards + 1
        if level >= max_level:
            return
        self.__hexGrid.set_level(level)
        self.__hexGrid.initialisationComplete()
        self.__board = self.__hexGrid.get_board()
        self.__rules = ActionRules(self.__board, self.__n_players)

# ---------------------------------------------------------Ai-----------------------------------------------------------#
    #play_ai_turn controls the AI player's turn according to the current game phase. It selects and executes the
    # appropriate action (placement, disk selection, pawn selection, or movement) based on the AI's decision.
    def play_ai_turn(self):
        if not self.get_current_player().get_is_ai():
            return
        self.__ai.init(self.__board, self.get_current_player(), self.__rules, self.__disk_value)
        if self.__phase == "PLACEMENT":
            tile = self.__ai.choose_placement_tile()
            if tile:
                self.place_pawn(tile)
        elif self.__phase == "WAIT_DISK":
            index = self.__ai.choose_disk()
            if index is not None:
                self.pick_disk(index)
            if self.__rules.must_pass_turn(self.get_current_player(),self.__disk_value):
                self.pass_turn()
        elif self.__phase == "SELECT_PAWN":
            self.__ai_best_pawn, self.__ai_best_move = self.__ai.choose_best_pawn_and_tile_by_move()
            if self.__ai_best_pawn:
                self.__selected_pawn = self.__ai_best_pawn
                self.select_pawn(self.__ai_best_pawn)
        elif self.__phase == "MOVE":
            if self.__ai_best_pawn and self.__ai_best_move:
                if self.__selected_pawn:
                    if self.move_pawn(self.__ai_best_move):
                        if not self.check_special_case(self.__ai_best_move):
                            self.set_selected_tile(None)
                            self.end_turn()
#---------------------------------------------------util function-------------------------------------------------------#

    @staticmethod
    def rotate_coords(q, r, steps):
        for _ in range(steps%6):
            q, r =-r, q+r
        return q, r

    def check_and_reset(self, player):
        hidden_disks = [d for d in player.get_disk_list() if d.is_hidden()]
        if not hidden_disks:
            self.__disk_manager.reset_disks(player)

    def check_plateau_completion(self):
        for row in self.__board:
            for tile in row:
                if tile.get_hole() and not tile.is_occupied():
                    return False

        for player in self.__players:
            pawns_to_remove = []
            for pawn in player.get_pawn_list():
                if pawn.get_tile() and not pawn.get_tile().get_hole():
                    pawns_to_remove.append(pawn)
            self.check_and_reset(player)

            for pawn in pawns_to_remove:
                tile = pawn.get_tile()
                if tile:
                    tile.remove_pawn()
                player.remove_pawn(pawn)
            player.check_elimination()
        return True

    def check_special_case(self, tile):
        if tile.get_special() and not self.__special_case:
            self.check_and_reset(self.get_current_player())
            self.__phase = "WAIT_DISK"
            self.__special_case = True
            self.__selected_tile = None
            return True
        return False

    def all_pawns_placed(self):
        if self.__game_mode == "classic":
            pawn_limits = {2: 10, 3: 7, 4: 6}
            required = pawn_limits[self.__n_players]
        else:
            pawn_limits = {
                3: {2: 8, 3: 6, 4: 4},
                4: {2: 12, 3: 9, 4: 7},
                5: {2: 16, 3: 10, 4: 7},
                6: {2: 16, 3: 10, 4: 7}
            }
            required = pawn_limits[self.__n_boards][self.__n_players]

        for player in self.__players:
            if len(player.get_pawn_list()) < required:
                return False
        return True

    def reset_to_select(self):
        self.__phase = "SELECT_PAWN"
        self.__selected_pawn = None


    def next_player(self):
        if self.__return_disk and self.__current_disk is not None:
            self.cancel_disk()

        self.__return_disk = False
        self.__disk_value = None
        self.__current_disk = None
        self.__selected_pawn = None
        self.__special_case = False

        self.__current_player_index = (self.__current_player_index + 1) % len(self.__players)
        while self.get_current_player().is_eliminated():
            self.__current_player_index = (self.__current_player_index + 1) % len(self.__players)
        if self.__phase == "PLACEMENT":
            return
        if not self.get_current_player().is_eliminated():
            self.check_and_reset(self.get_current_player())
            return


    def cancel_disk(self):
        if self.__current_disk is not None:
            self.__current_disk.hide()
            self.__current_disk = None


    def pass_turn(self):
        player = self.get_current_player()
        if self.__phase == "WAIT_DISK":
            if self.__rules.all_in_holes(player):
                self.__selected_tile = None
                self.next_player()
                self.__phase = "WAIT_DISK"
                return True

        elif self.__phase == "SELECT_PAWN":
            print(self.__disk_value, player)
            can_pass = self.__rules.must_pass_turn(player, self.__disk_value) or self.__rules.all_in_holes(player)
            if can_pass:
                self.__selected_tile = None
                self.next_player()
                self.__phase = "WAIT_DISK"
                return True
        return False

    def find_tile_by_coords(self, q, r, s):
        for row in self.__board:
            for tile in row:
                tq, tr, ts = tile.get_qrs()
                if tq == q and tr == r and ts == s:
                    return tile
        return None

#---------------------------------------------------getter/setter------------------------------------------------------#

    def get_board(self):
        return self.__board

    def get_n_boards(self):
        return self.__n_boards

    def get_phase(self):
        return self.__phase

    def set_phase(self, phase):
        self.__phase = phase

    def get_current_player(self):
        return self.__players[self.__current_player_index]

    def get_disk_value(self):
        return self.__disk_value

    def set_disk_value(self, value):
        self.__disk_value = value

    def get_selected_pawn(self):
        return self.__selected_pawn

    def set_selected_pawn(self, pawn):
        self.__selected_pawn = pawn

    def get_players(self):
        return self.__players

    def set_current_player_index(self, index):
        self.__current_player_index = index

    def is_game_over(self):
        return self.__game_over

    def get_winner(self):
        return self.__winner

    def get_selected_tile(self):
        return self.__selected_tile

    def set_selected_tile(self, tile):
        self.__selected_tile = tile

    def get_list_possible_move(self):
        pawn = self.__selected_pawn
        possible_tiles = self.__rules.possible_moves(pawn.get_tile(), self.__disk_value)
        return possible_tiles

    def get_current_level(self):
        return self.__hexGrid.get_level()

    def get_all_tiles_flat(self):
        return self.__hexGrid.get_all_tiles_flat()

    def get_can_pass(self):
        player = self.get_current_player()
        if self.__phase == "WAIT_DISK":
            return self.__rules.all_in_holes(player)
        elif self.__phase == "SELECT_PAWN":
            return self.__rules.must_pass_turn(player, self.__disk_value) or self.__rules.all_in_holes(player)
        return False