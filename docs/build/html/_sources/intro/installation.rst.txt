Installation du projet
======================

Prérequis
---------

Avant d'installer le projet, vérifiez que les outils suivants sont disponibles sur votre machine :

- Python 3 installé
- pip installé
- Git installé
- Un terminal (cmd, PowerShell, bash…)

Pour vérifier :

.. code-block:: bash

   python --version
   pip --version
   git --version

.. note::

   Sur certains systèmes, il faut utiliser ``python3`` et ``pip3`` à la place de ``python`` et ``pip``.

Cloner le projet
----------------

.. code-block:: bash

   gh repo clone Tristan-Fl/1Proj-TaupesEtCompagnie
   cd Tristan-Fl/1Proj-TaupesEtCompagnie

Créer un environnement virtuel
-------------------------------

.. code-block:: bash

   python -m venv .venv

Activer l'environnement virtuel
--------------------------------

Sous Windows
^^^^^^^^^^^^

.. code-block:: bash

   .venv\Scripts\activate

Sous Linux / macOS
^^^^^^^^^^^^^^^^^^

.. code-block:: bash

   source .venv/bin/activate

Mettre pip à jour
-----------------

.. code-block:: bash

   python -m pip install --upgrade pip

Installer Pygame
----------------

.. code-block:: bash

   pip install pygame

Vérifier que Pygame est bien installé
--------------------------------------

.. code-block:: bash

   python -c "import pygame; print(pygame.ver)"

Si aucune erreur n'apparaît, Pygame est correctement installé.

Lancer le projet
----------------

Depuis la racine du projet :

.. code-block:: bash

   python main_game.py

Structure de lancement recommandée
-----------------------------------

1. Ouvrir un terminal dans le dossier du projet.
2. Activer l'environnement virtuel.
3. Lancer le jeu avec ``python main_game.py``.
4. Pour le multijoueur, ouvrir un deuxième terminal/PC sur le même réseau.

Problèmes fréquents
--------------------

``python`` ou ``pip`` non reconnu
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Essayez avec :

.. code-block:: bash

   python3 --version
   pip3 --version

Si cela ne fonctionne pas, Python ou pip n'est probablement pas installé correctement.

Sous Linux
^^^^^^^^^^

Sur certaines distributions, des bibliothèques système SDL peuvent être nécessaires,
car Pygame s'appuie sur SDL2 et ses extensions pour l'affichage, l'audio et les polices.

Exemple sur Debian / Ubuntu :

.. code-block:: bash

   sudo apt install python3 python3-pip python3-venv

Sous macOS
^^^^^^^^^^

Si nécessaire, vous pouvez installer des dépendances SDL avec Homebrew avant d'installer Pygame :

.. code-block:: bash

   brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf portmidi
   pip install pygame