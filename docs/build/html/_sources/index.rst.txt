.. 1Proj-TaupesEtCompagnie documentation master file, created by
   sphinx-quickstart on Tue May  5 10:46:38 2026.
   You can adapt this file completely to your liking, but it should at least
   contain the root `toctree` directive.

1Proj-TaupesEtCompagnie documentation
=====================================

Projet de jeu de plateau hexagonal en Python/Pygame, SUPINFO Tours Groupe 1.

.. toctree::
   :maxdepth: 1
   :caption: Documentation technique

   all
   intro/installation
   intro/choix_techniques

.. toctree::
   :maxdepth: 1
   :caption: Manuel du jeu

   intro/user_manual
   tech/regles
   tech/lancer

.. toctree::
   :maxdepth: 1
   :caption: Architecture (UML)

   uml/arborescence
   uml/architecture

.. toctree::
   :maxdepth: 1
   :caption: Points d'entrée

   main

.. toctree::
   :maxdepth: 1
   :caption: Modèle de données

   algo/tile
   algo/pawn
   algo/disk
   algo/player
   algo/game_manager

.. toctree::
   :maxdepth: 1
   :caption: Moteur de jeu

   board/hexagonal_grid
   tech/board_transition
   tech/random_board
   hex
   algo/base_ai

.. toctree::
   :maxdepth: 1
   :caption: Réseau

   network/server
   network/client

.. toctree::
   :maxdepth: 1
   :caption: Composants transverses

   variable_ui
   ui/base_scene
   utils

.. toctree::
   :maxdepth: 1
   :caption: Scènes & Navigation

   ui/welcome
   ui/main_menu
   ui/mode
   ui/version
   ui/players
   ui/orientation
   ui/custom
   ui/network
   ui/settings
   ui/settings_ia
   ui/game_scene
   ui/game
   ui/victory
   ui/credits
   ui/loding

.. toctree::
   :maxdepth: 1
   :caption: Bonus

   ui/themes
   ui/guide
   audio
   translation