Arborescence du projet
======================

.. code-block:: text

    1Proj-TaupesEtCompagnie/
    ├── board/
    │   ├── map/
    │   │   ├── map1.txt
    │   │   ├── map2.txt
    │   │   ├── map3.txt
    │   │   ├── map4.txt
    │   │   └── map_custom.txt
    │   ├── hexagonal_grid.py
    │   └── tile.py
    ├── docs/
    │   ├── source/
    │   │   ├── _static/
    │   │   ├── _templates/
    │   │   ├── algo/
    │   │   │   ├── base_ai.rst
    │   │   │   ├── disk.rst
    │   │   │   ├── game_manager.rst
    │   │   │   ├── pawn.rst
    │   │   │   ├── player.rst
    │   │   │   └── tile.rst
    │   │   ├── board/
    │   │   │   └── hexagonal_grid.rst
    │   │   ├── intro/
    │   │   │   ├── assets/
    │   │   │   │   ├── 1_en_s.jpg
    │   │   │   │   ├── 1_en_t.jpg
    │   │   │   │   ├── 2_en_s.jpg
    │   │   │   │   ├── 2_en_t.jpg
    │   │   │   │   ├── 3_en_s.jpg
    │   │   │   │   └── 3_en_t.jpg
    │   │   │   ├── choix_techniques.rst
    │   │   │   ├── installation.rst
    │   │   │   └── user_manual.rst
    │   │   ├── network/
    │   │   │   ├── client.rst
    │   │   │   └── server.rst
    │   │   ├── ui/
    │   │   │   ├── base_scene.rst
    │   │   │   ├── credits.rst
    │   │   │   ├── custom.rst
    │   │   │   ├── game.rst
    │   │   │   ├── game_scene.rst
    │   │   │   ├── guide.rst
    │   │   │   ├── loding.rst
    │   │   │   ├── main_menu.rst
    │   │   │   ├── mode.rst
    │   │   │   ├── network.rst
    │   │   │   ├── orientation.rst
    │   │   │   ├── players.rst
    │   │   │   ├── settings.rst
    │   │   │   ├── settings_ia.rst
    │   │   │   ├── themes.rst
    │   │   │   ├── version.rst
    │   │   │   ├── victory.rst
    │   │   │   └── welcome.rst
    │   │   ├── uml/
    │   │   │   ├── assets/
    │   │   │   │   ├── classes/
    │   │   │   │   │   ├── classes.webp
    │   │   │   │   │   └── liaison_classes.webp
    │   │   │   │   ├── drawio/
    │   │   │   │   │   └── diagramme_cas_utilisation.drawio
    │   │   │   │   ├── diagramme_cas_utilisation.png
    │   │   │   │   └── diagramme_classes.png
    │   │   │   ├── arborescence.rst
    │   │   │   └── architecture.rst
    │   │   ├── audio.rst
    │   │   ├── conf.py
    │   │   ├── hex.rst
    │   │   ├── index.rst
    │   │   ├── translation.rst
    │   │   ├── utils.rst
    │   │   └── variable_ui.rst
    │   ├── Makefile
    │   └── make.bat
    ├── game/
    │   ├── core/
    ├── gameLogic/
    │   ├── ai/
    │   │   └── base_ai.py
    │   ├── core/
    │   │   ├── action_rules.py
    │   │   └── disk_manager.py
    │   ├── disk.py
    │   ├── game_manager.py
    │   ├── pawn.py
    │   └── player.py
    ├── network/
    │   ├── client.py
    │   └── server.py
    ├── ui/
    │   ├── assets/
    │   │   ├── agents/
    │   │   │   ├── backgrounds/
    │   │   │   │   ├── cover.png
    │   │   │   │   ├── game.png
    │   │   │   │   ├── menu.png
    │   │   │   │   ├── player.png
    │   │   │   │   ├── sad.png
    │   │   │   │   ├── win.png
    │   │   │   │   └── windgets.png
    │   │   │   ├── boards/
    │   │   │   │   ├── B1.png
    │   │   │   │   ├── B2.png
    │   │   │   │   ├── B3.png
    │   │   │   │   ├── B4.png
    │   │   │   │   └── custom.png
    │   │   │   ├── disks/
    │   │   │   │   ├── D0.png
    │   │   │   │   ├── D1.png
    │   │   │   │   ├── D2.png
    │   │   │   │   ├── D3.png
    │   │   │   │   ├── D4.png
    │   │   │   │   ├── D5.png
    │   │   │   │   └── D_return.png
    │   │   │   ├── holes/
    │   │   │   │   ├── H1.png
    │   │   │   │   ├── H2.png
    │   │   │   │   ├── H3.png
    │   │   │   │   └── H4.png
    │   │   │   ├── manual/
    │   │   │   │   ├── en/
    │   │   │   │   │   ├── 1_en.jpg
    │   │   │   │   │   ├── 2_en.jpg
    │   │   │   │   │   └── 3_en.jpg
    │   │   │   │   ├── fr/
    │   │   │   │       ├── 1_fr.jpg
    │   │   │   │       ├── 2_fr.jpg
    │   │   │   │       └── 3_fr.jpg
    │   │   │   ├── pawns/
    │   │   │       ├── blue.png
    │   │   │       ├── green.png
    │   │   │       ├── red.png
    │   │   │       └── yellow.png
    │   │   ├── audio/
    │   │   │   ├── music/
    │   │   │   │   ├── agents.mp3
    │   │   │   │   └── classic.mp3
    │   │   │   ├── sfx/
    │   │   │       ├── click.wav
    │   │   │       ├── disk.wav
    │   │   │       ├── hole.wav
    │   │   │       ├── hover.wav
    │   │   │       ├── move.wav
    │   │   │       ├── place.wav
    │   │   │       ├── special.wav
    │   │   │       └── win.wav
    │   │   ├── taupes/
    │   │   │   ├── backgrounds/
    │   │   │   │   ├── cover.png
    │   │   │   │   ├── game.png
    │   │   │   │   ├── menu.png
    │   │   │   │   ├── player.png
    │   │   │   │   ├── sad.png
    │   │   │   │   ├── widgets.png
    │   │   │   │   └── win.png
    │   │   │   ├── boards/
    │   │   │   │   ├── B1.png
    │   │   │   │   ├── B2.png
    │   │   │   │   ├── B3.png
    │   │   │   │   ├── B4.png
    │   │   │   │   └── custom.png
    │   │   │   ├── disks/
    │   │   │   │   ├── D0.png
    │   │   │   │   ├── D1.png
    │   │   │   │   ├── D2.png
    │   │   │   │   ├── D3.png
    │   │   │   │   ├── D4.png
    │   │   │   │   ├── D5.png
    │   │   │   │   └── D_return.png
    │   │   │   ├── holes/
    │   │   │   │   ├── H1.png
    │   │   │   │   ├── H2.png
    │   │   │   │   ├── H3.png
    │   │   │   │   └── H4.png
    │   │   │   ├── manual/
    │   │   │   │   ├── en/
    │   │   │   │   │   ├── 1_en.jpg
    │   │   │   │   │   ├── 2_en.jpg
    │   │   │   │   │   └── 3_en.jpg
    │   │   │   │   ├── fr/
    │   │   │   │       ├── 1_fr.jpg
    │   │   │   │       ├── 2_fr.jpg
    │   │   │   │       └── 3_fr.jpg
    │   │   │   ├── pawns/
    │   │   │       ├── blue.png
    │   │   │       ├── green.png
    │   │   │       ├── red.png
    │   │   │       └── yellow.png
    │   │   ├── arrow-right-from-bracket-solid.png
    │   │   └── gear-solid.png
    │   ├── scenes/
    │   │   ├── base_scene.py
    │   │   ├── credits.py
    │   │   ├── custom.py
    │   │   ├── game.py
    │   │   ├── guide.py
    │   │   ├── loading.py
    │   │   ├── main_menu.py
    │   │   ├── mode.py
    │   │   ├── network.py
    │   │   ├── orientation.py
    │   │   ├── players.py
    │   │   ├── settings.py
    │   │   ├── settings_ia.py
    │   │   ├── themes.py
    │   │   ├── version.py
    │   │   ├── victory.py
    │   │   └── welcome.py
    │   ├── audio_manager.py
    │   ├── hex_render.py
    │   ├── translation.py
    │   ├── utils.py
    │   └── variable_ui.py
    ├── README.md
    └── main_game.py
