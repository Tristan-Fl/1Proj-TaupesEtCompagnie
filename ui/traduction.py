class Traduction:
    def __init__(self):
        self.__lang = "fr"
        self._texts = self._texts = {
            "fr": {
                # --- General ---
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
                "are_you_sure" : "Êtes vous sûr ?",

                # --- Menu ---
                "play": "JOUER",
                "themes": "THÈMES",
                "settings": "PARAMÈTRES",
                "credits": "CRÉDITS",
                "versions": "VERSIONS",

                # --- Screen Display ---
                "fullscreen": "PLEIN ÉCRAN",
                "windowed": "FENÊTRÉ",
                "music": "MUSIQUE",

                # --- Network ---
                "local": "SOLO",
                "network": "EN RÉSEAU",
                "name": "NOM",
                "name_required": "Nom : requis",
                "code": "CODE",
                "join": "Rejoindre",
                "host": "HÉBERGER",
                "not_enough_players": "PAS ASSEZ DE JOUEURS",
                "lobby" : "SALON",
                "leaved": "QUITTER LE LOBBY",

                # --- AI ---
                "ai": "IA",
                "setting_ai": "PARAMÈTRES IA",
                "easy": "FACILE",
                "medium": "MOYEN",
                "hard": "DIFFICILE",

                # --- Game Mode ---
                "game_mode": "MODE DE JEU",
                "classic": "CLASSIQUE",
                "custom": "PERSONNALISÉ",
                "orientation": "ORIENTATION",
                "randomize": "ALÉATOIRE",

                # --- Board ---
                "board": "PLATEAU",
                "boards": "PLATEAUX",
                "number_of_boards": "NOMBRE DE PLATEAUX",

                # --- Player ---
                "players": "JOUEURS",
                "player": "JOUEUR",


                # --- Game Phase ---
                "placement": "PLACEMENT",
                "pick_a_disk": "TIRER UNE CARTE",
                "select_pawn": "SÉLECTIONNER UN PION",
                "move_pawn": "DÉPLACER LE PION",
                "pass_turn": "PASSER TOUR",
                "your_turn": "Ton tour",
                "waiting": "En attente",
                "eliminated" : "Éliminer"
            },

            "en": {
                # --- General ---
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
                "are_you_sure": "Are you sure ?",

                # --- Menu ---
                "play": "PLAY",
                "themes": "THEMES",
                "settings": "SETTINGS",
                "credits": "CREDITS",
                "versions": "VERSIONS",

                # --- Screen Display ---
                "fullscreen": "FULLSCREEN",
                "windowed": "WINDOWED",
                "music": "MUSIC",

                # --- Network ---
                "local": "SOLO",
                "network": "NETWORK",
                "name": "NAME",
                "name_required": "Name : required",
                "code": "CODE",
                "join" : "Join",
                "host": "HOST",
                "not_enough_players": "Not enough players",
                "lobby": "LOBBY",
                "leaved": "LEFT THE LOBBY",

                # --- AI ---
                "ai": "AI",
                "setting_ai": "AI SETTINGS",
                "easy": "EASY",
                "medium": "MEDIUM",
                "hard": "HARD",

                # --- Game Mode ---
                "game_mode": "GAME MODE",
                "classic": "CLASSIC",
                "custom": "CUSTOM",
                "orientation": "ORIENTATION",
                "randomize": "RANDOM",

                # --- Board ---
                "board": "BOARD",
                "boards": "BOARDS",
                "number_of_boards": "NUMBER OF BOARDS",

                # --- Player ---
                "players": "PLAYERS",
                "player": "PLAYER",

                # --- Game Phase ---
                "placement": "PLACEMENT",
                "pick_a_disk": "DRAW A CARD",
                "select_pawn": "SELECT A PAWN",
                "move_pawn": "MOVE PAWN",
                "pass_turn": "PASS TURN",
                "your_turn": "Your turn",
                "waiting": "Waiting",
                "eliminated": "Eliminated"
            },

            "es": {
                # --- General ---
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
                "are_you_sure": "¿Estás segura?",

                # --- Menu ---
                "play": "JUGAR",
                "themes": "TEMAS",
                "settings": "AJUSTES",
                "credits": "CRÉDITOS",
                "versions": "VERSIONES",

                # --- Screen Display ---
                "fullscreen": "PANTALLA COMPLETA",
                "windowed": "VENTANA",
                "music": "MÚSICA",

                # --- Network ---
                "local": "SOLO",
                "network": "RED",
                "name": "NOMBRE",
                "name_required": "Nombre : requerido",
                "code": "CÓDIGO",
                "join": "Unirse",
                "host": "ALOJAR",
                "not_enough_players": "No hay suficientes jugadores",
                "lobby": "Salón",
                "leaved": "SALIR DEL LOBBY",

                # --- AI ---
                "ai": "IA",
                "setting_ai": "AJUSTES IA",
                "easy": "FÁCIL",
                "medium": "MEDIO",
                "hard": "DIFÍCIL",

                # --- Game Mode ---
                "game_mode": "MODO DE JUEGO",
                "classic": "CLÁSICO",
                "custom": "PERSONALIZADO",
                "orientation": "ORIENTACIÓN",
                "randomize": "ALEATORIO",

                # --- Board ---
                "board": "TABLERO",
                "boards": "TABLEROS",
                "number_of_boards": "NÚMERO DE TABLEROS",

                # --- Player ---
                "players": "JUGADORES",
                "player": "JUGADOR",

                # --- Game Phase ---
                "placement": "COLOCACIÓN",
                "pick_a_disk": "SACAR UNA CARTA",
                "select_pawn": "SELECCIONAR UN PEÓN",
                "move_pawn": "MOVER EL PEÓN",
                "pass_turn": "PASAR TURNO",
                "your_turn": "Tu turno",
                "waiting": "Esperando",
                "eliminated": "Eliminado"
                },
            }

    def set_language(self, lang):
        if lang in self._texts:
            self.__lang = lang

    def get_ui_word(self, key):
        if key in self._texts[self.__lang]:
            return self._texts[self.__lang][key]
        return print(f"Error Loading Word {key}")

    def next_langage(self):
        langs = ["fr", "en", "es"]
        current_index = langs.index(self.__lang)
        next_index = (current_index + 1) % len(langs)
        self.__lang = langs[next_index]
