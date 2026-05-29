Choix techniques
================



Langage
----------------

La stack choisi est **Python**, le langage que nous maîtrisons majoritairement bien, nous laissant développer plus
efficacement sur la logique du gameplay plutôt que sur le langage.
Nous laissant la possibilité d'utiliser de nombreuses bibliothèques.

Bibliothèque graphique
--------------------------------

L'interface graphique est propulsé par **Pygame** est une bibliothèque Python dédiée à la création de jeux vidéo 2D et d'applications
multimédias. Elle est multiplateforme par nature : **Windows, Linux et macOS**
sans modifier une ligne de code.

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
La fiabilité ni la perte des paquets. Pour cela, nous avons utilisé les **sockets TCP de la bibliothèque
Standard Python**, sans aucune dépendance externe, gérant les threads et sockets.

Architecture du code
--------------------

Le projet est structuré en plusieurs domaines distincts : logique du jeu, plateaux, UI, réseau et
documentation. Chaque écran est encapsulé dans une classe héritant de ``BaseScene``, géré par un
gestionnaire central de scènes.

La logique du jeu (``gameLogic/``) est totalement découplée du rendu (``ui/``), tout comme la
logique hexagonale l'est de son affichage. Les plateaux sont décrits dans des fichiers ``.txt``,
ce qui simplifie la création de nouveaux niveaux. L'audio est centralisé dans ``audio_manager.py``
pour un contrôle unifié du volume.

Gestion des commits
--------------------------

Une convention de commits structurée, dérivée des *Conventional Commits*, est appliquée sur
l'ensemble du projet. Chaque message suit le format ``<type>(<domaine>): <action claire>``.

- **Types** — ``feat``, ``fix``, ``refactor``, ``docs``, ``test``, ``chore``, ``style``
- **Domaines** — ``board``, ``game``, ``ui``, ``network``, ``ai``, ``docs``

Cette convention rend l'historique Git lisible et permet d'identifier d'un coup d'œil la portée
de chaque modification.