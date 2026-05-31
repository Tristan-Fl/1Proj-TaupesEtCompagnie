Règles du jeu
=============

.. contents:: Sommaire
   :local:
   :depth: 2

----

Vue d'ensemble
--------------

**Taupes et Compagnie** est un jeu de stratégie abstrait pour 2 à 4 joueurs.
Les joueurs déplacent leurs pions à travers des plateaux hexagonaux empilés,
cherchant à atteindre le trou central du plateau inférieur où se trouve la **Pelle d'Or**.

----

Matériel
--------

- 10 pions par couleur (jaune, rouge, vert, bleu)
- 4 séries de 6 disques numérotés (une par couleur)
- 1 Pelle d'Or
- 4 plateaux hexagonaux (bleu, orange, rouge, vert)

.. note::
   Les couleurs des plateaux et celles des pions n'ont **aucun rapport** entre elles.

Les disques sont numérotés **1, 2, 2, 3, 3, 4** (deux fois les valeurs 2 et 3).

----

Mise en place
-------------

Les plateaux sont empilés dans cet ordre (du bas vers le haut) :

1. **Bleu** (plateau inférieur contient la Pelle d'Or)
2. **Orange**
3. **Rouge**
4. **Vert** (plateau supérieur là où les pions sont posés au départ)

En mode classique, chaque plateau peut être orienté dans **6 directions** au début de la partie
(1296 configurations possibles au total).

Nombre de pions par joueur selon le nombre de participants :

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Nombre de joueurs
     - Pions par joueur
   * - 2
     - 10
   * - 3
     - 7
   * - 4
     - 6

----

Déroulement d'une partie
-------------------------

Phase de pose
~~~~~~~~~~~~~

Les joueurs posent leurs pions à tour de rôle sur des cases **sans trous** du plateau supérieur.
Un seul pion par case. Chaque joueur pose un pion avant de passer la main.

Phase de mouvement
~~~~~~~~~~~~~~~~~~

À chaque tour, le joueur actif :

1. **Tire un disque** face cachée au hasard et le retourne pour révéler sa valeur.
   Quand tous ses disques sont retournés, il les mélange à nouveau face cachée.
2. **Déplace un pion** du nombre de cases indiqué par le disque, en respectant ces contraintes :

   - Déplacement en **ligne droite uniquement**.
   - Impossible de terminer sur une case **déjà occupée**.
   - Impossible de **passer au-dessus** d'un autre pion.
   - Si le seul pion déplaçable est dans un trou, il **doit** le quitter.
   - Si **tous** ses pions sont dans des trous, le joueur **peut** passer son tour.
   - Si **aucun** pion ne peut se déplacer, le joueur **doit** passer son tour.

Cases spéciales
~~~~~~~~~~~~~~~

Présentes sur tous les plateaux sauf le plateau supérieur.
Lorsqu'un pion arrive sur une case spéciale, le joueur **rejoue immédiatement**.
Ce second déplacement peut concerner n'importe quel pion, mais ne peut pas
se terminer sur une autre case spéciale.

Passage au plateau suivant
~~~~~~~~~~~~~~~~~~~~~~~~~~

Dès que **tous les trous** d'un plateau sont occupés, ce plateau est soulevé.
Tous les pions **non présents dans un trou** sont éliminés.
Tout joueur qui n'a plus de pions est **éliminé de la partie**.

----

Condition de victoire
---------------------

Le premier joueur à atteindre le **trou unique du plateau bleu** (inférieur) remporte la partie
et reçoit la Pelle d'Or.

.. note::
   En mode 2 joueurs, le pion doit emprunter un **chemin plein** pour atteindre le trou central.
   En mode 3 ou 4 joueurs, les chemins en pointillés sont également valables.

----

Mode personnalisable
--------------------

Les joueurs choisissent un nombre de plateaux entre **3 et 6**.
Les trous sont générés **aléatoirement**, sans superposition entre plateaux consécutifs.

Nombre de trous par niveau (du bas vers le haut) :

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Niveau
     - Nombre de trous
   * - 1 (inférieur)
     - 1
   * - 2
     - 4
   * - 3
     - 8
   * - 4
     - 13
   * - 5
     - 19
   * - 6 (supérieur)
     - 26

Les disques peuvent inclure la valeur **0** en mode personnalisable.
Toutes les autres règles restent identiques au mode classique.

----

.. seealso::

   - :doc:`/manual/lancer` Comment lancer le jeu
   - :doc:`/intro/installation` Installation du projet
