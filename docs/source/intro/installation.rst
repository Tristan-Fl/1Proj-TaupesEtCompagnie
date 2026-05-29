Installation du projet
======================

Deux méthodes d'installation sont disponibles : **exécutable précompilé** ou **depuis les sources**.

----

Méthode 1 Exécutable
-------------------------------------

Aucun prérequis logiciel n'est nécessaire. L'exécutable embarque Python et Pygame.

Télécharger l'exécutable
^^^^^^^^^^^^^^^^^^^^^^^^^

Rendez-vous sur la page **Releases** du dépôt GitHub :

.. code-block:: text

   https://github.com/Tristan-Fl/1Proj-TaupesEtCompagnie/releases

Téléchargez le fichier correspondant à votre système :

.. list-table::
   :header-rows: 1
   :widths: 20 40

   * - Système
     - Fichier à télécharger
   * - Windows
     - ``TaupesEtCompagnie.exe``
   * - macOS
     - ``TaupesEtCompagnie.app`` (archive ``.zip``)
   * - Linux
     - ``TaupesEtCompagnie`` (binaire ELF)

Lancer le jeu
^^^^^^^^^^^^^

Sous Windows
""""""""""""

Double-cliquez sur ``TaupesEtCompagnie.exe``.


Windows peut afficher un avertissement SmartScreen lors du premier lancement.
Cliquez sur **"Informations complémentaires"** puis **"Exécuter quand même"**.

Sous macOS
""""""""""

Décompressez l'archive ``.zip``, puis double-cliquez sur ``TaupesEtCompagnie.app``.

Si macOS bloque l'ouverture :

.. code-block:: bash

   xattr -cr TaupesEtCompagnie.app

Sous Linux
""""""""""

Rendez le binaire exécutable, puis lancez-le :

.. code-block:: bash

   chmod +x TaupesEtCompagnie
   ./TaupesEtCompagnie

----

Méthode 2 Depuis les sources
----------------------------------------------

Prérequis
^^^^^^^^^

Vérifiez que les outils suivants sont disponibles sur votre machine :

- Python 3.10 ou supérieur
- pip
- Git
- Un terminal (cmd, PowerShell, bash…)

.. code-block:: bash

   python --version
   pip --version
   git --version

Sur certains systèmes, utilisez ``python3`` et ``pip3`` à la place de ``python`` et ``pip``.

Cloner le projet
^^^^^^^^^^^^^^^^

.. code-block:: bash

   git clone https://github.com/Tristan-Fl/1Proj-TaupesEtCompagnie.git
   cd 1Proj-TaupesEtCompagnie

Créer et activer un environnement virtuel
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: bash

   python -m venv .venv

Sous Windows :

.. code-block:: bash

   .venv\Scripts\activate

Sous Linux / macOS :

.. code-block:: bash

   source .venv/bin/activate

Installer les dépendances
^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: bash

   python -m pip install --upgrade pip
   pip install pygame pyinstaller

Lancer le projet
^^^^^^^^^^^^^^^^

Depuis la racine du projet :

.. code-block:: bash

   python main_game.py

----

Générer l'exécutable (développeurs)
-------------------------------------

L'exécutable est généré avec **PyInstaller**. Depuis la racine du projet, avec l'environnement virtuel activé :

Sous Windows
^^^^^^^^^^^^

.. code-block:: bash

   pyinstaller --onefile --windowed --name TaupesEtCompagnie \
       --add-data "ui/assets;ui/assets" \
       --add-data "board/map;board/map" \
       main_game.py

Sous Linux / macOS
^^^^^^^^^^^^^^^^^^

.. code-block:: bash

   pyinstaller --onefile --windowed --name TaupesEtCompagnie \
       --add-data "ui/assets:ui/assets" \
       --add-data "board/map:board/map" \
       main_game.py

.. note::

   Le séparateur ``--add-data`` est ``;`` sous Windows et ``:`` sous Linux/macOS.

L'exécutable généré se trouve dans le dossier ``dist/``.

.. warning::

   PyInstaller génère un exécutable pour le système sur lequel il est lancé.
   Pour distribuer sur les trois plateformes, il faut donc builder séparément
   sur Windows, macOS et Linux (ou utiliser une CI GitHub Actions).

----