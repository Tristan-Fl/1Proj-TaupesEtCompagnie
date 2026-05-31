Lancer le jeu
=============

.. contents:: Sommaire
   :local:
   :depth: 2

----

Prérequis
---------

- Python 3.10 ou supérieur
- Pygame installé (voir :doc:`/intro/installation`)

----

Démarrage rapide
----------------

Depuis la racine du projet, lancez :

.. code-block:: bash

   python main_game.py

Sous Windows, un double-clic sur ``main_game.py`` fonctionne également
si Python est correctement associé aux fichiers ``.py``.

L'exécutable précompilé (si disponible dans ``releases/``) peut être lancé directement
sans installation de Python.

----

Navigation dans les menus
--------------------------

Au lancement, l'écran d'accueil s'affiche. Voici le parcours typique :

.. list-table::
   :header-rows: 1
   :widths: 10 35 55

   * - Étape
     - Écran
     - Ce que vous faites
   * - 1
     - **Accueil**
     - Cliquez sur « Jouer »
   * - 2
     - **Mode de jeu**
     - Choisissez *Classique* ou *Personnalisable*
   * - 3
     - **Version**
     - Choisissez *Local*, *Réseau* ou *Contre l'IA*
   * - 4
     - **Nombre de joueurs**
     - Sélectionnez 2, 3 ou 4
   * - 5
     - **Orientation** *(mode classique uniquement)*
     - Choisissez l'orientation de chaque plateau
   * - 6
     - **Nombre de plateaux** *(mode personnalisable uniquement)*
     - Choisissez entre 3 et 6 plateaux
   * - 7
     - **Plateau de jeu**
     - La partie commence

Tous les menus se pilotent **entièrement à la souris**.

----

Mode réseau
-----------

Pour jouer en réseau sur plusieurs machines :

1. **Sur la machine hôte** : choisissez *Réseau* puis *Héberger*.
   L'adresse IP et le port s'affichent à l'écran.
2. **Sur les machines clientes** : choisissez *Réseau* puis *Rejoindre*,
   puis saisissez l'adresse IP de l'hôte.
3. Une fois tous les joueurs connectés, la partie démarre automatiquement.

.. note::
   Toutes les machines doivent être sur le même réseau local,
   ou le port doit être ouvert si vous jouez via Internet.

----

Paramètres & thèmes
--------------------

Accessible depuis l'icône ⚙️ en haut à droite de l'écran d'accueil :

- **Thème graphique** : basculez entre le thème *Taupes* (original) et *Agents*.
- **Langue** : français ou anglais.
- **Volume** : musique et effets sonores réglables indépendamment.

----

Rejouer
-------

En fin de partie, l'écran de victoire propose :

- **Rejouer** relance une partie avec les mêmes paramètres.
- **Menu principal** retour à l'accueil pour changer de mode ou de joueurs.
- **Quitter** ferme l'application.

----

.. seealso::

   - :doc:`/manual/regles` Règles complètes du jeu
   - :doc:`/intro/installation` Installation pas à pas
