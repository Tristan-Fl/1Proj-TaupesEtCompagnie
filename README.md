# Taupes et Compagnie

Adaptation numérique du jeu de plateau Taupes et Compagnie (© Virginia Charves & Bertram Kaes / Ravensburger)

**Python** 3.11.x & **Pygame** 2.5.2

---

## Installation

```bash
git clone https://github.com/<votre-org>/taupes-et-compagnie.git
cd taupes-et-compagnie
```

Créer et activer l'environnement virtuel :

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

Installer les dépendances et lancer le jeu :

```bash
pip install -r requirements.txt
python main_game.py
```

---

## Exécutables

Disponibles dans [\1Proj-TaupesEtCompagnie\releases](../../releases) sans avoir besoin d'installer Python :

- Windows : `taupes.exe`
- macOS : `Non compilé`
- Linux : `Non compilé`

---

## Documentation technique

La documentation technique est consultable :

http://localhost:63342/1Proj-TaupesEtCompagnie/docs/build/html/index.html

Depuis le fichier : [\1Proj-TaupesEtCompagnie\docs\build\html\index.html](docs/build/html/index.html)

Il peut avoir besoin de régénérer la documentation avant de l'ouvrir en utilisant les commandes suivantes :

Windows
```bash
cd docs
```
```bash
.\make.bat html
```

MacOS
```bash
cd docs
```
```bash
make html
```

---

## Manuel du jeu

Le manuel utilisateur est disponible sous trois formes.

PDF : [\1Proj-TaupesEtCompagnie\docs\User_manual.pdf](docs/User_manual.pdf)

Sur la documentation : [\1Proj-TaupesEtCompagnie\docs\build\html\intro\user_manual.html](\docs\build\html\intro\user_manual.html)

Dans le jeu : [scène guide](\ui\scenes\guide.py)

--- 
## Bonus

- Possibilité de jouer contre une IA avec différents niveaux (Essay, Medium, Hard)
- Choix entre deux thèmes de jeu, différents plateaux, différentes images de menu, pion...
- Guide disponible pour les utilisateurs, leur expliquant les règles du jeu.
- Gestion de musiques différentes selon les thèmes, mais aussi des effets sonores.
- Traduction du jeu en deux langues FR/EN