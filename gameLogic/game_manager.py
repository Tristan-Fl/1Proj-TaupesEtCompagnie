from board.hexagonal_grid import HexGrid
from gameLogic.core.disk_manager import DiskManager
from gameLogic.player import Player
from gameLogic.core.action_rules import ActionRules
from gameLogic.pawn import Pawn
from gameLogic.ai.base_ai import BaseAI

class GameManager:
    """
    Orchestrate the entire game logic.

    Manages the cycle of a game: initialization of players and the board,
    sequence of game phases (placement, disc selection, movement),
    transitions between levels, elimination of players and determination of the winner.

    Game phases:
        PLACEMENT: Players place their pieces on the board.
        WAIT_DISK: The player chooses a disk to reveal.
        SELECT_PAWN: The player selects a piece to move.
        MOVE: The player chooses the destination tile.
        END_TURN: End of round, passing to next player.
        GRID_OVER: All the holes are filled, grid change.
        GAME_OVER: The game is over.

    Attributes:
        __hexGrid (HexGrid): Manager of the hexagonal grid.
        __board (list): Common game board.
        __n_players (int): Number of players.
        __players (list): List of players.
        __current_player_index (int): Index of the player whose turn it is.
        __game_mode (str): Game mode ("classic" or "custom").
        __n_boards (int): Number of levels/decks in the game.
        __version (str): Game version ("ai" or other).
        __ai (BaseAI): Instance of AI.
        __ai_best_move (Tile: Best AI-calculated target tile.
        __ai_best_pawn: Best pawn calculated by AI.
        __disk_manager (DiskManager): Disk manager.
        __rules (ActionRules): Common movement rules.
        __phase (str): Current game phase.
        __selected_pawn: Currently selected pawn.
        __selected_tile (Tile): Tile currently selected.
        __special_case (bool): True if the player is on a special case this turn.
        __game_over (bool): True if the game is over.
        __winner (Player): Winning player, or None if not determined.
        __disk_value (int): Value of disk played this turn.
        __current_disk (Disk): Disk currently revealed.
        __return_disk (bool): True if the disk must be returned at the end of the turn.
    """

    def __init__(self, game_mode, n_players, n_boards, version, level):
        """
        Initializes the game manager and launches the placement phase.

        Args:
            game_mode (str): Game mode ("classic" or "custom").
            n_players (int): Number of players (2 to 4).
            n_boards (int): Number of levels/boards in the game.
            version (str): Game version ("ia" to play against the AI).
            level (str): AI difficulty level ("easy", "medium" or "hard").
        """
        self.__hexGrid = HexGrid(game_mode,n_boards)
        self.__board = self.__hexGrid.initialisationComplete()
        self.__n_players = n_players
        self.__players = []
        self.__current_player_index = 0
        self.__game_mode = game_mode
        self.__n_boards = n_boards
        self.__version = version

        self.__ai = BaseAI(level, self) if self.__version == "ai" else None
        self.__ai_best_move = None
        self.__ai_best_pawn = None

        self.__disk_manager = DiskManager(game_mode)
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

        self.init_players()


    def init_players(self):
        """
        Create players, distribute their disks and initialize the rules.

        In the "ai" version, the player with an index of 0 is human and the following
        are marked as AI. The movement rules are instantiated
        once all the players have been created.
        """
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

    # -- Phases de jeu --

    def place_pawn(self, tile):
        """
        Place a player’s piece on a tile during the PLACEMENT phase.

        Check that the tile is valid (no holes, special or occupied).
        If all the pieces have been placed, resets the disks and passes
        in the WAIT_DISK phase.

        Args:
            tile (Tile): The tile on which to place the pawn.

        Returns:
            bool: True if the placement was successful, False otherwise.
        """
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
        """
        Reveals the disk at the given index and moves to the SELECT_PAWN phase.

        Args:
            index (int): Index of the disc to be revealed in the current player list.

        Returns:
            int: The value of the revealed disk, or None if the action is invalid.
        """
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
        """
        Selects a pawn to move during the SELECT_PAWN phase.

        Check that the pawn belongs to the current player and that he has
        of at least one possible movement with the revealed disc.

        Args:
            pawn (Pawn): The piece to select.

        Returns:
            bool: True if the selection is valid, False otherwise.
        """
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
        """
        Moves the selected token to the destination tile.

        Check that the destination is part of the possible movements.
        If all the holes are filled after moving, switch to GRID_OVER.

        Args:
            destination_tile (Tile): The destination tile of the move.

        Returns:
            bool: True if the move was successful, False otherwise.
        """
        if self.__phase != "MOVE":
            return False

        pawn = self.__selected_pawn
        possible_tiles = self.__rules.possible_moves(pawn.get_tile(), self.__disk_value)

        if destination_tile not in possible_tiles:
            return False

        # Move the piece: release the old tile and occupy the new one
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
        """
        Finish the current player’s turn and move on to the next player.

        Returns:
            bool: True if the end of turn was applied, False if the phase is incorrect.
        """
        if self.__phase != "END_TURN":
            return False
        self.next_player()
        self.__phase = "WAIT_DISK"
        return True

    def change_grid(self):
        """
        Go to the next level by loading a new grid.

        Saves the positions of the pieces, increments the level, and reloads
        the board. If the last level is exceeded, trigger GAME_OVER.
        The pieces are repositioned on the corresponding tiles of the new grid.

        Returns:
            bool: True if the grid change has been made, False if the phase is incorrect.
        """
        if self.__phase != "GRID_OVER":
            return False

        # Save the pawn coordinates before reloading the grid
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

        # Replace each piece on the corresponding tile of the new grid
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
        """
        Determines and saves the winner if only one player remains active.

        A player is considered active if he still has at least one pawn.
        Triggers GAME_OVER if condition is met.
        """
        alive_players = [p for p in self.__players if len(p.get_pawn_list()) > 0]
        if len(alive_players) == 1:
            self.__phase = "GAME_OVER"
            self.__winner = alive_players[0]
            self.__game_over = True

    def reload_grid_for_level(self, level):
        """
        Recharge the grid for a given level without changing the phase.

        Args:
            level (int): The level to load.
        """
        if level is None:
            return
        max_level = self.__n_boards + 1
        if level >= max_level:
            return
        self.__hexGrid.set_level(level)
        self.__hexGrid.initialisationComplete()
        self.__board = self.__hexGrid.get_board()
        self.__rules = ActionRules(self.__board, self.__n_players)

    # -- AI --

    def play_ai_turn(self):
        """
        Automatically executes the AI player’s turn according to the current phase.

        Do not perform any action if the current player is not an AI.
        Delegates decisions to BaseAI and calls for appropriate game methods:
            PLACEMENT -> choose_placement_tile() + place_pawn()
            WAIT_DISK -> choose_disk() + pick_disk(); skip the round if necessary
            SELECT_PAWN -> choose_best_pawn_and_tile_by_move() + select_pawn()
            MOVE -> move_pawn(); handles special boxes and end_turn()
        """
        if self.__version != "ai" or self.__ai is None:
            return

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

    # -- Utils function --

    def check_and_reset(self, player):
        """
        Resets the player’s disks if there are no hidden ones left.

        Args:
            player (Player): The player whose disks we check.
        """
        hidden_disks = [d for d in player.get_disk_list() if d.is_hidden()]
        if not hidden_disks:
            self.__disk_manager.reset_disks(player)

    def check_plateau_completion(self):
        """
        Check if all the holes on the board are filled with pieces.

        If that’s the case, remove the pieces not located on holes,
        updates the elimination status of players and resets their disks.

        Returns:
            bool: True if all the holes are filled, False otherwise.
        """
        for row in self.__board:
            for tile in row:
                if tile.get_hole() and not tile.is_occupied():
                    return False

        # All the holes are filled: remove the pieces from the holes
        for player in self.__players:
            pawns_to_remove = []
            for pawn in player.get_pawn_list():
                if pawn.get_tile() and not pawn.get_tile().get_hole():
                    pawns_to_remove.append(pawn)
            self.check_and_reset(player)

            for pawn in pawns_to_remove:
                tile = pawn.get_tile()
                player.remove_pawn(pawn)
            player.check_elimination()
        return True

    def check_special_case(self, tile):
        """
        Manages the landing on a special box by granting an additional turn of the disc.

        If the pawn has just arrived on a special case and it is not
        Already have a special round, reset the player’s disks and play again
        in the WAIT_DISK phase.

        Args:
            tile (Tile): The tile on which the pawn has just landed.

        Returns:
            bool: True if the special box has been activated, False otherwise.
        """
        if tile.get_special() and not self.__special_case:
            self.check_and_reset(self.get_current_player())
            self.__phase = "WAIT_DISK"
            self.__special_case = True
            self.__selected_tile = None
            return True
        return False

    def all_pawns_placed(self):
        """
        Check if all players have placed the required number of pieces.

        The number required depends on the game mode, the number of players
        and the number of trays.

        Returns:
            bool: True if all players have reached their pawn quota.
        """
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
        """
        Resets the phase to SELECT_PAWN and deselects the current token.
        """
        self.__phase = "SELECT_PAWN"
        self.__selected_pawn = None

    def next_player(self):
        """
        Passes to the next uneliminated player and resets the turn state.

        Cancel the current disk if __return_disk is True, reset to zero
        the value of the disk, the selected token, and the special case state.
        Automatically skips eliminated players.
        """
        if self.__return_disk and self.__current_disk is not None:
            self.cancel_disk()

        self.__return_disk = False
        self.__disk_value = None
        self.__current_disk = None
        self.__selected_pawn = None
        self.__special_case = False

        self.__current_player_index = (self.__current_player_index + 1) % len(self.__players)

        # Jump the eliminated players
        while self.get_current_player().is_eliminated():
            self.__current_player_index = (self.__current_player_index + 1) % len(self.__players)
        if self.__phase == "PLACEMENT":
            return
        if not self.get_current_player().is_eliminated():
            self.check_and_reset(self.get_current_player())
            return

    def cancel_disk(self):
        """
        Returns the current drive to hidden state and deselects it.

        Used to cancel a revealed disc without the trick having been played.
        """
        if self.__current_disk is not None:
            self.__current_disk.hide()
            self.__current_disk = None

    def pass_turn(self):
        """
        Allows the current player to skip his turn if conditions are met.

        In WAIT_DISK phase: allowed if all the pieces are in holes.
        In SELECT_PAWN phase: allowed if no movement is possible
        or if all the pieces are in holes.

        Returns:
            bool: True if the round has been completed, False if the conditions are not met.
        """
        player = self.get_current_player()
        if self.__phase == "WAIT_DISK":
            if self.__rules.all_in_holes(player):
                self.__selected_tile = None
                self.next_player()
                self.__phase = "WAIT_DISK"
                return True

        elif self.__phase == "SELECT_PAWN":
            can_pass = self.__rules.must_pass_turn(player, self.__disk_value) or self.__rules.all_in_holes(player)
            if can_pass:
                self.__selected_tile = None
                self.next_player()
                self.__phase = "WAIT_DISK"
                return True
        return False

    def find_tile_by_coords(self, q, r, s):
        """
        Search for a tile by its axial coordinates in the current plate.

        Args:
            q (int): Axial coordinate q.
            r (int): Axial coordinate r.
            s (int): Axial coordinate s.

        Returns:
            Tile: The corresponding tile, or None if not found.
        """
        for row in self.__board:
            for tile in row:
                tq, tr, ts = tile.get_qrs()
                if tq == q and tr == r and ts == s:
                    return tile
        return None

    # -- GETTERS / SETTERS --

    def get_n_boards(self):
        """
        Returns the number of levels/trays in the game.
        """
        return self.__n_boards

    def get_phase(self):
        """
        Returns the current game phase.
        """
        return self.__phase

    def set_phase(self, phase):
        """
        Forces the game phase to a given value.

        Args:
            phase (str): The new game phase.
        """
        self.__phase = phase

    def get_current_player(self):
        """
        Returns the player whose turn it is now.
        """
        return self.__players[self.__current_player_index]

    def get_disk_value(self):
        """
        Returns the value of the disc played this turn, or None if none is revealed.
        """
        return self.__disk_value

    def set_disk_value(self, value):
        """
        Sets the current disk value manually.

        Args:
            value (int): Value to assign.
        """
        self.__disk_value = value

    def get_selected_pawn(self):
        """
        Returns the currently selected token, or None.
        """
        return self.__selected_pawn

    def set_selected_pawn(self, pawn):
        """
        Sets the selected token.

        Args:
            pawn (Pawn | None): The pawn to select.
        """
        self.__selected_pawn = pawn

    def get_players(self):
        """
        Returns the list of all players.
        """
        return self.__players

    def set_current_player_index(self, index):
        """
        Sets the index of the current player.

        Args:
            index (int): Index in the list of players.
        """
        self.__current_player_index = index

    def get_winner(self):
        """
        Returns the winning player, or None if the game isn’t over.
        """
        return self.__winner

    def get_selected_tile(self):
        """
        Returns the currently selected tile, or None.
        """
        return self.__selected_tile

    def set_selected_tile(self, tile):
        """
        Sets the selected tile.

        Args:
            tile (Tile | None): The tile to select.
        """
        self.__selected_tile = tile

    def get_list_possible_move(self):
        """
        Returns the list of accessible tiles for the selected token.

        Returns:
            list: List of tiles reachable with the current disk.
        """
        pawn = self.__selected_pawn
        return self.__rules.possible_moves(pawn.get_tile(), self.__disk_value)

    def get_current_level(self):
        """
        Returns the number of the level currently loaded.
        """
        return self.__hexGrid.get_level()

    def get_all_tiles_flat(self):
        """
        Returns all tiles on the board as a flat list.
        """
        return self.__hexGrid.get_all_tiles_flat()

    def get_can_pass(self):
        """
        Indicates whether the current player is allowed to skip his turn.

        Returns:
            bool: True if the turn can be made, False otherwise.
        """
        player = self.get_current_player()
        if self.__phase == "WAIT_DISK":
            return self.__rules.all_in_holes(player)
        elif self.__phase == "SELECT_PAWN":
            return self.__rules.must_pass_turn(player, self.__disk_value) or self.__rules.all_in_holes(player)
        return False