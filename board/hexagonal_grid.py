import random
from board.tile import Tile

class HexGrid:
    """
    Manages the hexagonal grid of the game board.

    Responsible for loading maps from text files, for generating
    random holes and special boxes, and the initialization of the tiles
    with their axial coordinates (q, r, s).

    Attributes:
        MAPS (dict): Map file paths by game mode and level.
        HOLES_BY_BOARD_LEVEL (dict): Number of holes per number of trays and per level.
    """

    # Map file paths by game mode and level.
    MAPS = {
        "classic": {
            1: "board/map/map1.txt",
            2: "board/map/map2.txt",
            3: "board/map/map3.txt",
            4: "board/map/map4.txt",
        },
        "custom": {
            1: "board/map/map_custom.txt",
            2: "board/map/map_custom.txt",
            3: "board/map/map_custom.txt",
            4: "board/map/map_custom.txt",
        }
    }

    # Number of holes to be placed according to the number of trays and the current level
    HOLES_BY_BOARD_LEVEL = {
        3: {1: 8, 2: 4, 3: 1},
        4: {1: 13, 2: 8, 3: 4, 4: 1},
        5: {1: 19, 2: 13, 3: 8, 4: 4, 5: 1},
        6: {1: 26, 2: 19, 3: 13, 4: 8, 5: 4, 6: 1}
    }

    def __init__(self, game_mode, n_boards):
        """
        Initializes a new hexagonal grid.

        Args:
            game_mode (str): Game mode, either "classic" or "custom".
            n_boards (int): Number of trays, determines the amount of holes to be placed.
        """

        self.__board = None
        self.__levelMap = 1
        self.__map = ""
        self.__raw_lines = []
        self.__n_boards = n_boards

        self.__used_holes = []
        self.__game_mode = game_mode


    def initialisationComplete(self):
        """
        Execute the full tray initialization.

        Load the level configuration, read the map file,
        generates the random elements if the mode is "custom",
        then instantiates all the tiles with their coordinates.
        """

        self.load_level_config()
        self.get_grid_by_files()
        if self.__game_mode == "custom":
            self.generate_random_map(self.get_nb_holes())
        self.initialise_board()
        return self.__board

    def load_level_config(self):
        """
        Initialize the map according to the level and the mode, then store the path

        Returns:
            bool: True if the configuration was found and loaded, False otherwise.
        """

        mode_maps = self.MAPS.get(self.__game_mode)
        if mode_maps is None:
            return False

        map_path = mode_maps.get(self.__levelMap)
        if map_path is None:
            return False

        self.__map = map_path
        return True

    def get_grid_by_files(self):
        """
        Read the map file and build the raw integer values grid.

        Blank lines are ignored. Each numeric character in each
        line is converted to an integer; the dots '.' serve as separators
        of columns and are excluded.

        Returns:
            bool: True once read and parsed.
        """

        with open(self.__map, "r") as myFile:
            lignes = myFile.readlines()
        self.__raw_lines = [line.strip() for line in lignes if line.strip()]
        self.__board = [[int(c) for c in line if c != '.'] for line in self.__raw_lines]
        return True

    def generate_random_map(self, nb_holes):
        """
        Randomly generates holes (and special cases from level 2+) on the map.

        Positions marked '0' in the raw lines are candidates. Holes
        selections are encoded as '5', special boxes as '6'. The positions already
        used as holes are stored in __used_holes for the following levels.

        Args:
            nb_holes (int): Number of holes to place on this level.
        """

        # Collect all free positions ('0') in the raw grid
        positions_zero = []
        for i, raw in enumerate(self.__raw_lines):
            for j, char in enumerate(raw):
                if char == '0':
                    positions_zero.append((i, j))

        # Randomly selects the positions of the holes among the available boxes
        available_pos = [p for p in positions_zero if p not in self.__used_holes]
        holes_choose = random.sample(positions_zero, min(nb_holes, len(available_pos)))

        self.__used_holes= holes_choose.copy()

        # From level 2, place special boxes on the remaining positions
        if self.__levelMap != 1:
            nb_specials = 4
            remaining_pos = [p for p in positions_zero if p not in holes_choose]
            special_chooses = random.sample(remaining_pos, min(nb_specials, len(remaining_pos)))

            for i, j in special_chooses:
                liste_raw = list(self.__raw_lines[i])
                liste_raw[j] = '6'
                self.__raw_lines[i] = ''.join(liste_raw)

        # Encode the selected holes as '5' in the raw lines
        for i, j in holes_choose:
            liste_raw = list(self.__raw_lines[i])
            liste_raw[j] = '5'
            self.__raw_lines[i] = ''.join(liste_raw)

    def initialise_board(self):
        """
        Instantiates the Tile objects and places them in the board.

        Calculates the axial coordinates (q, r, s) of each tile from
        of its position in the raw lines, by centering the grid around
        origin. Then apply the type of box (hole, special,
        restricted) according to the value read from the file.

        Recognized values:
            5 -> hole (set_hole)
            6 -> special case (set_special)
            7 -> restricted box (set_restricted)
        """

        rows = len(self.__raw_lines)
        half = rows // 2
        max_len = max(len(l) for l in self.__raw_lines)

        for i, raw_line in enumerate(self.__raw_lines):
            r_coord = i - half
            tile_index = 0

            for col_idx, char in enumerate(raw_line):
                # The dots are separators, not tiles
                if char == '.':
                    continue

                # Hexagonal axis coordinates
                q_coord = col_idx - max_len // 2
                s_coord = -q_coord - r_coord

                tile = Tile(q_coord, r_coord, s_coord)
                value = int(char)

                # Applies the type of box according to the encoded value
                if value == 5:
                    tile.set_hole()
                elif value == 6:
                    tile.set_special()
                elif value == 7:
                    tile.set_restricted()

                self.__board[i][tile_index] = tile
                tile_index += 1

    def get_nb_holes(self):
        """
        Returns the number of holes to place for the current level and number of trays.
        """
        return self.HOLES_BY_BOARD_LEVEL[self.__n_boards][self.__levelMap]

    def get_board(self):
        """
        Retourne le plateau de tuiles.
        """
        return self.__board

    def get_level(self):
        """
        Returns the map level currently loaded.
        """
        return self.__levelMap

    def set_level(self, level):
        """
        Sets the map level to load.
        """
        self.__levelMap = level

    def get_all_tiles_flat(self):
        """
        Retourne toutes les tuiles du plateau sous forme de liste à plat.
        """
        tiles = []
        for row in self.__board:
            for tile in row:
                tiles.append(tile)
        return tiles