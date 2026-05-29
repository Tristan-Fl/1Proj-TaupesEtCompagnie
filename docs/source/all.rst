Documentation technique
=======================

Cette page est le **point d'entrée unique** de la documentation technique.
Elle résume chaque grand aspect du projet et renvoie vers la page dédiée pour les détails.

.. note::
   Cette documentation est destinée à des professionnels du domaine (développeurs, correcteurs).
   Pour les règles du jeu et l'utilisation, voir le :doc:`Manuel du jeu </tech/regles>`.

----

.. contents:: Sommaire rapide
   :local:
   :depth: 1

----

1. Choix techniques
--------------------

Le projet est développé en **Python** avec la bibliothèque graphique **Pygame**.
Ce choix garantit la portabilité sur Linux, Windows et macOS sans dépendances lourdes,
tout en offrant une gestion fine des événements souris et du rendu 2D adapté au jeu.
Tous les algorithmes de gestion hexagonale sont implémentés **sans bibliothèque externe**.

Détails complets : :doc:`/intro/choix_techniques`

----

2. Structures de données
-------------------------

Le jeu repose sur quatre structures principales :

- **Tile** — case hexagonale identifiée par des coordonnées axiales ``(q, r, s)``.
  Peut être vide, occupée, un trou, une case spéciale ou restreinte.
- **Pawn** — pion associé à un joueur, positionné sur une ``Tile``.
- **Disk** — disque numéroté déterminant la distance de déplacement d'un tour.
  Peut être caché ou révélé.
- **Player** — joueur (humain ou IA), possède une liste de pions et de disques.
  Peut être éliminé en cours de partie.

L'ensemble est coordonné par le **GameManager** qui maintient un état global cohérent,
y compris en mode réseau.

Détail de chaque classe :
:doc:`/algo/tile` · :doc:`/algo/pawn` · :doc:`/algo/disk` · :doc:`/algo/player` · :doc:`/algo/game_manager`

----

3. Grille hexagonale
---------------------

Les plateaux sont gérés par la classe ``HexGrid``.
Chaque plateau est chargé depuis un fichier texte (``board/map/``) où chaque chiffre
encode un type de case :

.. list-table::
   :header-rows: 1
   :widths: 15 85

   * - Valeur
     - Signification
   * - ``0``
     - Case normale
   * - ``5``
     - Trou
   * - ``6``
     - Case spéciale (bonus de rejouer)
   * - ``7``
     - Case restreinte

À l'initialisation, la grille est convertie en objets ``Tile`` avec leurs coordonnées
``(q, r, s)``, ce qui simplifie les calculs de déplacement et de voisinage.
En mode classique, les maps sont fixes. En mode personnalisable, trous et cases spéciales
sont générés aléatoirement.

Algorithme complet : :doc:`/tech/board_transition`

----

4. Déplacement des pions
-------------------------

Le déplacement suit plusieurs phases enchaînées :

1. Le joueur révèle un disque sa valeur fixe la distance autorisée.
2. Le joueur sélectionne un pion valide.
3. ``ActionRules`` calcule les cases accessibles (ligne droite, sans obstacle,
   case d'arrivée libre).
4. Le joueur choisit sa destination.
5. La grille est mise à jour (case quittée, nouvelle position, état du plateau).

Si le pion arrive sur une **case spéciale**, le joueur peut rejouer immédiatement
(sans terminer sur une case spéciale une seconde fois).

Algorithme complet : :doc:`/algo/game_manager`

----

5. Passage d'un plateau à l'autre
-----------------------------------

Lorsque **tous les trous d'un plateau sont remplis**, le niveau suivant se charge :

- Les coordonnées ``(q, r, s)`` des pions dans les trous sont sauvegardées.
- La nouvelle grille est initialisée.
- Les pions survivants sont repositionnés automatiquement sur les tuiles correspondantes.
- Le moteur graphique recalcule taille des hexagones, centrage et coordonnées écran.
- Les joueurs sans pions restants sont éliminés.

Algorithme complet : :doc:`/board/hexagonal_grid`

----

6. Création aléatoire des plateaux (mode personnalisable)
----------------------------------------------------------

En mode ``custom``, les plateaux sont générés dynamiquement :

- À partir des cases ``0`` (libres) du fichier de map, un sous-ensemble est
  tiré aléatoirement pour y placer les trous.
- Le nombre de trous par niveau suit une table de configuration fixe
  ``(1, 4, 8, 13, 19, 26)``.
- Les positions choisies sont mémorisées pour éviter la superposition entre niveaux consécutifs.
- À partir du niveau 2, des cases spéciales sont ajoutées sur les positions restantes.
- Le tout est encodé dans la grille avant l'initialisation des ``Tile``.

Algorithme complet : :doc:`/tech/random_board`

----

7. Jeu en réseau
-----------------

Le réseau fonctionne sur un modèle **client/serveur** :

- Chaque client envoie des **actions simples** au serveur
  (placement, choix de disque, déplacement, passer son tour).
- Le serveur exécute la logique via ``GameManager``, met à jour l'état global
  et le renvoie à **tous les clients**.
- Chaque client applique cet état via ``apply_game_state()`` — tous les ordinateurs
  partagent ainsi exactement le même plateau à chaque instant.

Ce modèle centralise la logique et élimine tout risque de désynchronisation.

Détails : :doc:`/network/server` · :doc:`/network/client`

----

8. Composants graphiques
-------------------------

L'interface est découpée en **scènes indépendantes** (menus, plateau de jeu, victoire…),
chacune héritant de ``BaseScene``. Les variables graphiques globales (couleurs, polices,
tailles) sont centralisées dans ``variable_ui``.

Scènes disponibles : :doc:`\variable_ui` · :doc:`/ui/base_scene` · :doc:`/ui/game_scene` · :doc:`/ui/game`

----