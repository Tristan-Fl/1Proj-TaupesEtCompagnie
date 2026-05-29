Passage d'un plateau à l'autre
===============================

.. contents:: Sommaire
   :local:
   :depth: 2

----

Vue d'ensemble
--------------

Le passage de plateau se déclenche dès que **tous les trous du niveau actuel sont occupés**
par des pions. C'est le ``GameManager`` qui surveille cette condition après chaque déplacement.

Ce mécanisme est central dans le jeu : il élimine les pions hors-trous, fait progresser la
partie vers le plateau inférieur, et peut éliminer des joueurs.

----

Déclenchement
-------------

Après chaque déplacement, le ``GameManager`` appelle une vérification :

.. code-block:: python

   # Pseudo-code simplifié
   if all(tile.is_occupied for tile in grid.holes):
       trigger_level_transition()

----

Étapes de la transition
------------------------

1. **Sauvegarde des positions survivantes**

   Les coordonnées axiales ``(q, r, s)`` de chaque pion présent dans un trou
   sont mémorisées avant de décharger la grille :

   .. code-block:: python

      survivors = {
          pawn: (pawn.tile.q, pawn.tile.r, pawn.tile.s)
          for pawn in all_pawns
          if pawn.tile.is_hole
      }

2. **Élimination des pions hors-trous**

   Tous les pions non présents dans un trou sont supprimés de leurs joueurs respectifs.
   Tout joueur dont la liste de pions devient vide est **éliminé de la partie**.

3. **Chargement du niveau suivant**

   La ``HexGrid`` charge le fichier de map du niveau inférieur (``map1.txt``, ``map2.txt``…)
   et réinitialise toutes les tuiles.

4. **Repositionnement automatique des survivants**

   Chaque pion survivant est replacé sur la tuile correspondant à ses coordonnées ``(q, r, s)``
   dans la nouvelle grille :

   .. code-block:: python

      for pawn, (q, r, s) in survivors.items():
          new_tile = new_grid.get_tile(q, r, s)
          pawn.place_on(new_tile)

5. **Recalcul graphique**

   Le moteur de rendu (``hex_render.py``) recalcule automatiquement :

   - La taille des hexagones (adaptée au nouveau plateau)
   - Le centrage du plateau dans la fenêtre
   - Les coordonnées écran de chaque tuile
   - Les assets et arrière-plans du niveau

----

Cas particulier plateau final (bleu)
---------------------------------------

Sur le plateau inférieur (bleu), un seul trou existe au centre.
Dès qu'un pion l'atteint, la condition de victoire est vérifiée immédiatement.
Le plateau n'est **pas soulevé** : la Pelle d'Or est révélée et la partie s'arrête.

.. seealso::

   - :doc:`/algo/game_manager` Gestion complète des tours et de la victoire
   - :doc:`/board/hexagonal_grid` Structure de la grille et des tuiles
