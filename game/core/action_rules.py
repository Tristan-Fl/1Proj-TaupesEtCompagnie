#Ce joueur va maintenant devoir déplacer l'un de ses pions, au choix, du nombre de cases inscrit sur le disque qu'il vient
# de retourner :

#Les déplacement se font nécessairement en ligne droite. possible move
#On ne peut pas terminer un déplacement sur une case déjà occupée (quelque soit le pion y figurant). possible move
#On ne peut pas passer au-dessus d'un autre pion (quelque soit sa couleur). possible move
#On doit donc passer au-dessus de cases vides (qu'elles soient spéciales ou non, voir plus loin). possible move
#On doit nécessairement chercher à déplacer un pion, et si le seul pion pouvant se déplacer est dans un trou alors il doit quitter celui-ci.
#Si tous les pions d'un joueur sont dans des trous, il peut cependant choisir de passer son tour afin de ne pas perdre ses positions.
#Si un joueur ne peut déplacer aucun de ses pions, il doit nécessairement passer son tour.

from board.hexagonal_grid import HexGrid
from board.tile import Tile
from game.player import Player

class ActionRules:
    def __init__(self, board: HexGrid):
        self.__board = board.get_board()
        self.__directions = [
            (+1, -1, 0), (+1, 0, -1), (0, +1, -1),
            (-1, +1, 0), (-1, 0, +1), (0, -1, +1)
        ]

    def possible_moves(self, start_tile, disk_value):

        q, r, s = start_tile.get_qrs()
        possible_tiles = []

        for dq, dr, ds in self.__directions:

            current_q = q
            current_r = r
            current_s = s

            valid = True
            next_tile = None

            for step in range(disk_value):

                current_q += dq
                current_r += dr
                current_s += ds

                next_tile = self.get_tile(current_q, current_r, current_s)

                if next_tile is None:
                    valid = False
                    break

                elif next_tile.is_occupied():
                    valid = False
                    break

            if valid:
                possible_tiles.append(next_tile)

        return possible_tiles

    def selectPawn(self, pawn, player, disk_value):
        if pawn.get_player() != player:
            return False
        elif len(self.possible_moves(pawn, disk_value)) > 0:
            return True
        return False

    def can_pass_turn(self, player, disk_value):
        pawns = player.get_pawn()
        all_in_holes = True
        any_move_possible = False

        for pawn in pawns:
            if not pawn.get_tile().get_hole():
                all_in_holes = False

            moves = self.possible_moves(pawn.get_tile(), disk_value)
            if moves:
                any_move_possible = True

        if not any_move_possible:
            return True

        if all_in_holes:
            return True
        return False

    def check_plateau_completion(self):
        all_occupied = True
        for row in self.__board:
            for tile in row:
                if tile.get_hole():
                    if not tile.is_occupied():
                        all_occupied = False
                        break
            if not all_occupied:
                break

        if all_occupied:
            for player in self.__players:
                pawns_to_remove = []
                for pawn in player.get_pawn_list():
                    tile = pawn.get_tile()
                    if not tile.get_hole():
                        tile.remove_pawn()
                        pawns_to_remove.append(pawn)

                for pawn in pawns_to_remove:
                    player.remove_pawn(pawn)

                if len(player.get_pawn_list()) == 0:
                    player.check_elimination()

        return all_occupied