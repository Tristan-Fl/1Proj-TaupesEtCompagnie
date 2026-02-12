#Ce joueur va maintenant devoir déplacer l'un de ses pions, au choix, du nombre de cases inscrit sur le disque qu'il vient
# de retourner :

#Les déplacement se font nécessairement en ligne droite. possible move
#On ne peut pas terminer un déplacement sur une case déjà occupée (quelque soit le pion y figurant). possible move
#On ne peut pas passer au-dessus d'un autre pion (quelque soit sa couleur). possible move
#On doit donc passer au-dessus de cases vides (qu'elles soient spéciales ou non, voir plus loin). possible move
#On doit nécessairement chercher à déplacer un pion, et si le seul pion pouvant se déplacer est dans un trou alors il doit quitter celui-ci.
#Si tous les pions d'un joueur sont dans des trous, il peut cependant choisir de passer son tour afin de ne pas perdre ses positions. select pawn
#Si un joueur ne peut déplacer aucun de ses pions, il doit nécessairement passer son tour. select pawn

from board.hexagonal_grid import HexGrid
from board.tile import Tile

class ActionRules:
    def __init__(self, board: HexGrid):
        self.__board = board.get_board()

    def possibleMove(self, start_tile, disk_value):
        destinations = []

        directions = [
            (+1, -1, 0), (+1, 0, -1), (0, +1, -1),
            (-1, +1, 0), (-1, 0, +1), (0, -1, +1)
        ]

        q1, r1, s1 = start_tile.get_qrs()

        for dq, dr, ds in directions:
            to_q = q1 +dq
            to_r = r1 +dr
            to_s = s1 +ds

        