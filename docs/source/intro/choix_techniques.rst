Choix techniques
================

.. raw:: html

   <p>
     <img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white">
     <img src="https://img.shields.io/badge/Pygame-brightgreen?logo=python&logoColor=white">
     <img src="https://img.shields.io/badge/TCP%2FIP-gray?logo=cisco&logoColor=white">
     <img src="https://img.shields.io/badge/Windows-0078D4?logo=windows&logoColor=white">
     <img src="https://img.shields.io/badge/Linux-FCC624?logo=linux&logoColor=black">
     <img src="https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white">
     <img src="https://img.shields.io/badge/GitHub-181717?logo=github&logoColor=white">
   </p>

Langage
----------------

La stack choisi est **Python**, le langage que nous maîtrisons majoritairement bien, nous laissant développer plus
efficacement sur la logique du gameplay plutôt que sur le langage.
Nous laissant la possibilité d'utiliser de nombreuses bibliothèques.

Bibliothèque graphique
--------------------------------

L'interface graphique est propulsé par **Pygame** est une bibliothèque Python dédiée à la création de jeux vidéo 2D et d'applications
multimédias. Elle est multiplateforme par nature : **Windows, Linux et macOS**
sans modifier une ligne de code et à condition de pouvoir compiler avec.

Elle simplifie la gestion des graphismes, des images et du son. La prise en charge native des
événements clavier enrichit la navigation dans les scènes et rend les déplacements plus fluides
pour le joueur, en complément de la gestion à la souris. Sa documentation et la communauté derrière
nous a permis de répondre rapidement à toutes nos questions techniques.

Protocole réseau
-----------------------

Le **TCP** a été retenu pour le mode réseau car il garantit que toutes les données arrivent à destination,
sans perte et dans le bon ordre. Essentiel pour synchroniser les actions des joueurs et les
événements du jeu.

TCP est également plus simple à implémenter qu'UDP, car il ne nécessite pas de gérer manuellement
La fiabilité ni la perte des paquets. Pour cela, nous avons utilisé les **sockets TCP de la bibliothèque Standard Python**,
sans aucune dépendance externe, gérant les **threads et sockets**.

Architecture du code
--------------------

Le projet est structuré en plusieurs domaines distincts :
    - Logique du jeu
    - plateaux
    - UI
    - Réseau
    - Documentation

:doc:`-> Voir l'arborescense <../uml/arborescence>`

Chaque écran hérite de :doc:`BaseScene <../ui/base_scene>`, géré par un gestionnaire central de scènes dans le :doc:`main_game.py <../main>`.

La logique du jeu (``gameLogic/``) est totalement découplée du rendu (``ui/``), tout comme la logique hexagonale l'est de son affichage.

Les plateaux sont décrits dans des fichiers ``.txt``, ce qui simplifie la création de nouveaux niveaux.

L'audio est dans :doc:`audio_manager.py <../audio>` pour un contrôle unifié du volume.

Gestion des commits
--------------------------

Nous nous somme basé sur les bases des conventional commits, que nous avons appliquée sur
l'ensemble du projet. Chaque message suit le format

.. code-block:: bash

   <type>(<domaine>): <action claire>

- **Types** = ``feat``, ``fix``, ``refactor``, ``docs``, ``test``, ``chore``, ``style``
- **Domaines** = ``board``, ``game``, ``ui``, ``network``, ``ai``, ``docs``

Rendant l'historique Git lisible et permet d'identifier d'un coup d'œil la portée
de chaque modification.