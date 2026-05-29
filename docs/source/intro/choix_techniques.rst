Choix techniques
================

**Voici nos choix pour développer ce projet :**

- Python :
    Nous avons choisi Python parce que c’est le langage que nous maîtrisons le mieux. Cela nous a permis de développer plus efficacement, de prototyper rapidement notre jeu et de nous concentrer sur la logique du gameplay plutôt que sur la complexité du langage. Python contient également un grand nombre de bibliothèques nous aidant grandement au développement de ce projet.

- Pygame :
    Pygame est une bibliothèque Python dédiée exclusivement à la création de jeux vidéo 2D et d’applications multimédias. C’est un ensemble de modules Python multiplateformes, ce qui veut dire que le jeu fonctionne sur Windows, Linux et macOS sans changer le code. De plus, elle permet d'implémenter des graphismes, images et sons bien plus facilement qu'avec d'autres bibliothèques du même language. Enfin, c'est un language très documenté, ce qui nous à permis d'avoir toutes les réponses à nos questions.

- TCP :
    Nous avons choisi TCP pour le mode réseau de notre jeu car c'est un protocole fiable qui garantit que toutes les données arrivent à destination, sans perte et dans le bon ordre. Cela est essentiel pour synchroniser correctement les actions des joueurs et les événements importants du jeu. TCP est aussi plus simple à implémenter que UDP, car il ne nécessite pas de gérer manuellement la fiabilité et le réordonnancement des paquets.

- Gestion du code
    Nous avons structuré le projet en plusieurs catégories distinctes : logique du jeu, plateaux, UI, réseau et documentation. Chaque écran est encapsulé dans une classe héritant de BaseScene, géré par un gestionnaire central de scènes. La logique du jeu (gameLogic/) est totalement découplée du rendu (ui/), tout comme la logique hexagonale l'est de son rendu. Les plateaux sont décrits dans des fichiers .txt, simplifiant la création de nouveaux niveaux. Le multijoueur utilise les sockets TCP de la bibliothèque standard, sans dépendance externe. Enfin, l'audio est centralisé dans un audio_manager.py pour un contrôle unifié du volume.

- Gestion des commits(Git) :
   Nous utilisons une convention de commits structurée, dérivée des Conventional Commits, renforcée par domaine. Chaque message suit le format *<type>(<domaine>)*: *<action claire>*, avec des types stricts *(feat, fix, refactor, docs, test, chore, style)* et des domaines obligatoires *(board, game, ui, network, ai, docs)*. Cette convention rend l'historique Git lisible, facilite la revue de code et permet d'identifier immédiatement la portée de chaque modification.