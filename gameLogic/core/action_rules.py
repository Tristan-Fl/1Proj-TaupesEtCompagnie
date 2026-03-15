#Ce joueur va maintenant devoir déplacer l'un de ses pions, au choix, du nombre de cases inscrit sur le disque qu'il vient
# de retourner :

#Les déplacements se font nécessairement en ligne droite. possible move
#On ne peut pas terminer un déplacement sur une case déjà occupée (quelque soit le pion y figurant). possible move
#On ne peut pas passer au-dessus d'un autre pion (quelque soit sa couleur). possible move
#On doit donc passer au-dessus de cases vides (qu'elles soient spéciales ou non, voir plus loin). possible move
#À deux joueurs, on ne peut pas entrer dans un trou si le déplacement passe par une case spéciale en pointillé.
#À trois ou quatre joueurs, on peut entrer dans un trou par n'importe quel chemin, plein ou pointillé.
#On doit nécessairement chercher à déplacer un pion, et si le seul pion pouvant se déplacer est dans un trou alors il doit quitter celui-ci.
#Si tous les pions d'un joueur sont dans des trous, il peut cependant choisir de passer son tour afin de ne pas perdre ses positions.
#Si un joueur ne peut déplacer aucun de ses pions, il doit nécessairement passer son tour.

class ActionRules:
    def __init__(self, board, player_count):
        self.__board = board
        self.__player_count = player_count
        self.__directions = [
            (+1, -1, 0), (+1, 0, -1), (0, +1, -1),
            (-1, +1, 0), (-1, 0, +1), (0, -1, +1)
        ]

    # Obtien la tile de board et vérifie si elle est dans la liste
    def get_tile(self,q,r,s):
        for row in self.__board:
            for tile in row:
                if tile.get_qrs() == (q, r, s):
                    return tile
        return None

    # Vérifie si le mouvement vers le trou est autorisé
    def can_enter_hole(self, target_tile, crossed_restricted):
        if self.__player_count == 2:
            if target_tile.get_hole() and crossed_restricted:
                return False
        return True

    # Mets dans une liste tous les moves faisable par le pion
    def possible_moves(self, start_tile, disk_value):

        q, r, s = start_tile.get_qrs()
        possible_tiles = []

        for dq, dr, ds in self.__directions:

            current_q = q
            current_r = r
            current_s = s

            valid = True
            next_tile = None
            crossed_restricted = False

            for step in range(disk_value):

                current_q += dq
                current_r += dr
                current_s += ds

                next_tile = self.get_tile(current_q, current_r, current_s)

                if next_tile is None:
                    valid = False
                    break

                if next_tile.is_occupied():
                    valid = False
                    break

                if start_tile.is_restricted() or next_tile.is_restricted():
                    crossed_restricted = True

            if valid and self.can_enter_hole(next_tile, crossed_restricted):
                possible_tiles.append(next_tile)

        return possible_tiles


    # Vérifie si le pion peut être choisi par le joueur
    def selectPawn(self, pawn, player, disk_value):
        if pawn.get_player() != player.get_id():
            return False

        moves = len(self.possible_moves(pawn.get_tile(), disk_value))
        return moves > 0


    # Vérifie si le joueur peut passer son tour
    def must_pass_turn(self, player, disk_value):
        for pawn in player.get_pawn_list():
            tile = pawn.get_tile()
            if tile and self.possible_moves(tile, disk_value):
                return False
        return True

    def all_in_holes(self, player):
        for pawn in player.get_pawn_list():
            tile = pawn.get_tile()
            if tile and not tile.get_hole():
                return False
        return True