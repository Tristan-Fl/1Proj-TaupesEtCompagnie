Création aléatoire des plateaux
================================

.. contents:: Sommaire
   :local:
   :depth: 2

----

Vue d'ensemble
--------------

En mode **personnalisable**, les plateaux ne sont pas prédéfinis.
Leurs trous et cases spéciales sont générés aléatoirement à partir d'un fichier
de map de base (``board/map/map_custom.txt``) qui ne contient que des cases normales (``0``).

L'algorithme garantit qu'**aucun trou de deux niveaux consécutifs ne se superpose**,
ce qui assure la jouabilité de la progression.

----

Table de configuration
-----------------------

Le nombre de trous par niveau est fixé selon la table suivante :

.. list-table::
   :header-rows: 1
   :widths: 20 20 60

   * - Niveau
     - Trous
     - Remarque
   * - 1 (inférieur)
     - 1
     - Trou central unique condition de victoire
   * - 2
     - 4
     -
   * - 3
     - 8
     -
   * - 4
     - 13
     -
   * - 5
     - 19
     -
   * - 6 (supérieur)
     - 26
     - Pas de cases spéciales sur ce niveau

Cette table est définie dans ``HOLES_BY_BOARD_LEVEL`` dans le code.

----

Algorithme de génération
-------------------------

Pour chaque niveau, de bas en haut :

1. **Lecture des positions libres** toutes les cases ``0`` du fichier ``map_custom.txt``
   constituent le pool de positions disponibles.

2. **Exclusion des positions utilisées** les positions déjà choisies pour le niveau
   immédiatement supérieur sont retirées du pool (anti-superposition).

3. **Tirage aléatoire des trous** ``n`` positions sont choisies aléatoirement
   (``n`` selon la table ci-dessus) et encodées en ``5`` dans la grille.

4. **Mémorisation** les positions choisies sont stockées pour servir d'exclusion
   au niveau suivant.

5. **Ajout des cases spéciales** (niveaux 2 et supérieurs uniquement) parmi les
   positions restantes (ni trous, ni déjà exclues), 4 cases sont tirées aléatoirement
   et encodées en ``6``.

6. **Initialisation des tuiles** la grille ainsi encodée est convertie en objets
   ``Tile`` avec leurs coordonnées axiales ``(q, r, s)``.

.. code-block:: python

   # Pseudo-code simplifié
   used_positions = set()

   for level in range(num_boards, 0, -1):
       free = all_positions - used_positions
       holes = random.sample(free, HOLES_BY_BOARD_LEVEL[level])
       used_positions = set(holes)   # exclusion pour le niveau suivant

       if level < num_boards:        # pas de spéciales sur le plateau supérieur
           remaining = free - set(holes)
           specials = random.sample(remaining, 4)
           encode(specials, tile_type=6)

       encode(holes, tile_type=5)
       init_tiles(level)

----

Encodage dans la grille
------------------------

Les valeurs encodées dans la grille correspondent aux types de cases suivants :

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Valeur
     - Type de case
   * - ``0``
     - Case normale
   * - ``5``
     - Trou
   * - ``6``
     - Case spéciale (bonus de rejouer)
   * - ``7``
     - Case restreinte (accès conditionnel selon le nombre de joueurs)

.. seealso::

   - :doc:`/board/hexagonal_grid` Chargement et structure de la grille
   - :doc:`/algo/board_transition` Passage entre niveaux
