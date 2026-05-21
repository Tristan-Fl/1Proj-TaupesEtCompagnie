class Traduction:
    def __init__(self):
        self.__lang = "eng"
        self._texts = self._texts = {
            "fr": {
                # --- Général ---
                "langage" : "Language",
                "country" : "FRANÇAIS",
                "TPC": "TAUPE ET COMPAGNIE",
                "back": "RETOUR",
                "quit": "MENU",
                "exit": "QUITTER LE JEU",
                "yes": "OUI",
                "no": "NON",
                "press_key_to_enter": "Entrer une touche pour continuer...",
                "loading": "Chargement",
                "set": "PAR",

                # --- Menu principal ---
                "play": "JOUER",
                "themes": "THÈMES",
                "settings": "PARAMÈTRES",
                "credits": "CRÉDITS",
                "versions": "VERSIONS",

                # --- Affichage ---
                "fullscreen": "PLEIN ÉCRAN",
                "windowed": "FENÊTRÉ",
                "music": "MUSIQUE",

                # --- Réseau ---
                "local": "SOLO",
                "network": "EN RÉSEAU",
                "name": "NOM",
                "name_required": "Nom : requis",
                "code": "CODE",
                "host": "HÉBERGER",
                "not_enough_players": "PAS ASSEZ DE JOUEURS",
                "leaved": "QUITTER LE LOBBY",

                # --- IA ---
                "ai": "IA",
                "setting_ai": "PARAMÈTRES IA",
                "easy": "FACILE",
                "medium": "MOYEN",
                "hard": "DIFFICILE",

                # --- Mode de jeu ---
                "game_mode": "MODE DE JEU",
                "classic": "CLASSIQUE",
                "custom": "PERSONNALISÉ",
                "orientation": "ORIENTATION",
                "randomize": "ALÉATOIRE",

                # --- Plateau ---
                "board": "PLATEAU",
                "boards": "PLATEAUX",
                "number_of_boards": "NOMBRE DE PLATEAUX",

                # --- Joueurs ---
                "players": "JOUEURS",
                "player": "JOUEUR",

                # --- Phases de jeu ---
                "placement": "PLACEMENT",
                "pick_a_disk": "TIRER UNE CARTE",
                "select_pawn": "SÉLECTIONNER UN PION",
                "move_pawn": "DÉPLACER LE PION",
                "pass_turn": "PASSER SON TOUR",
                "your_turn": "Ton tour",
                "waiting": "En attente",
            },

            "en": {
                # --- Général ---
                "langage": "Langage",
                "country": "ENGLISH",
                "TPC": "TAUPE AND COMPANY",
                "back": "BACK",
                "quit": "MENU",
                "exit": "EXIT THE GAME",
                "yes": "YES",
                "no": "NO",
                "press_key_to_enter": "Press a key to enter...",
                "loading": "Loading",
                "set": "SET",

                # --- Menu principal ---
                "play": "PLAY",
                "themes": "THEMES",
                "settings": "SETTINGS",
                "credits": "CREDITS",
                "versions": "VERSIONS",

                # --- Affichage ---
                "fullscreen": "FULLSCREEN",
                "windowed": "WINDOWED",
                "music": "MUSIC",

                # --- Réseau ---
                "local": "SOLO",
                "network": "NETWORK",
                "name": "NAME",
                "name_required": "Name : required",
                "code": "CODE",
                "host": "HOST",
                "not_enough_players": "Not enough players",
                "leaved": "LEFT THE LOBBY",

                # --- IA ---
                "ai": "AI",
                "setting_ai": "AI SETTINGS",
                "easy": "EASY",
                "medium": "MEDIUM",
                "hard": "HARD",

                # --- Mode de jeu ---
                "game_mode": "GAME MODE",
                "classic": "CLASSIC",
                "custom": "CUSTOM",
                "orientation": "ORIENTATION",
                "randomize": "RANDOM",

                # --- Plateau ---
                "board": "BOARD",
                "boards": "BOARDS",
                "number_of_boards": "NUMBER OF BOARDS",

                # --- Joueurs ---
                "players": "PLAYERS",
                "player": "PLAYER",

                # --- Phases de jeu ---
                "placement": "PLACEMENT",
                "pick_a_disk": "DRAW A CARD",
                "select_pawn": "SELECT A PAWN",
                "move_pawn": "MOVE PAWN",
                "pass_turn": "PASS TURN",
                "your_turn": "Your turn",
                "waiting": "Waiting",
            },

            "es": {
                # --- Général ---
                "langage": "Langage",
                "country": "ESPAÑOL",
                "TPC": "TOPO Y COMPAÑÍA",
                "back": "VOLVER",
                "quit": "MENÚ",
                "exit": "SALIR DEL JUEGO",
                "yes": "SÍ",
                "no": "NO",
                "press_key_to_enter": "Pulsa una tecla para continuar...",
                "loading": "Cargando",
                "set": "POR",

                # --- Menu principal ---
                "play": "JUGAR",
                "themes": "TEMAS",
                "settings": "AJUSTES",
                "credits": "CRÉDITOS",
                "versions": "VERSIONES",

                # --- Affichage ---
                "fullscreen": "PANTALLA COMPLETA",
                "windowed": "VENTANA",
                "music": "MÚSICA",

                # --- Réseau ---
                "local": "SOLO",
                "network": "RED",
                "name": "NOMBRE",
                "name_required": "Nombre : requerido",
                "code": "CÓDIGO",
                "host": "ALOJAR",
                "not_enough_players": "No hay suficientes jugadores",
                "leaved": "SALIR DEL LOBBY",

                # --- IA ---
                "ai": "IA",
                "setting_ai": "AJUSTES IA",
                "easy": "FÁCIL",
                "medium": "MEDIO",
                "hard": "DIFÍCIL",

                # --- Mode de jeu ---
                "game_mode": "MODO DE JUEGO",
                "classic": "CLÁSICO",
                "custom": "PERSONALIZADO",
                "orientation": "ORIENTACIÓN",
                "randomize": "ALEATORIO",

                # --- Plateau ---
                "board": "TABLERO",
                "boards": "TABLEROS",
                "number_of_boards": "NÚMERO DE TABLEROS",

                # --- Joueurs ---
                "players": "JUGADORES",
                "player": "JUGADOR",

                # --- Phases de jeu ---
                "placement": "COLOCACIÓN",
                "pick_a_disk": "SACAR UNA CARTA",
                "select_pawn": "SELECCIONAR UN PEÓN",
                "move_pawn": "MOVER EL PEÓN",
                "pass_turn": "PASAR TURNO",
                "your_turn": "Tu turno",
                "waiting": "Esperando",
                },
            }

    def set_language(self, lang):
        if lang in self._texts:
            self.__lang = lang

    def get_ui_word(self, key):
        if key in self._texts[self.__lang]:
            return self._texts[self.__lang][key]
        return print(f"Error Loading Word {key}")

    def next_language(self):
        langs = ["fr", "en", "es"]
        current_index = langs.index(self.__lang)
        next_index = (current_index + 1) % len(langs)
        self.__lang = langs[next_index]
