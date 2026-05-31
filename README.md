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
- macOS : `taupes.app.zip`
- Linux : `taupes` (binaire ELF)

---

## Documentation technique

La documentation technique est consultable directement ici : [\1Proj-TaupesEtCompagnie\docs\build\html\index.html](docs/build/html/index.html)

Pour la regénérer depuis les sources :

Sur windows
```bash
cd docs && .\make.bat html
```

Sur mac
```bash
cd docs && make html
```

---

## Manuel du jeu

Le manuel utilisateur est disponible ici : [\1Proj-TaupesEtCompagnie\docs\User_manual.pdf](docs/User_manual.pdf)