class Translation:
    def __init__(self):
        self.__lang = "fr"
        self._texts = self._texts = {
            "fr": {
                # General
                "langage" : "Language",
                "country" : "FRANÇAIS",
                "TPC": "TAUPE ET COMPAGNIE",
                "back": "RETOUR",
                "quit": "MENU",
                "main_menu" :"MENU PRINCIPAL",
                "exit": "QUITTER",
                "yes": "OUI",
                "no": "NON",
                "press_key_to_enter": "Entrer une touche pour continuer...",
                "loading": "Chargement",
                "set": "PAR",
                "are_you_sure" : "Êtes vous sûr ?",

                # Menu
                "play": "JOUER",
                "themes": "THÈMES",
                "settings": "PARAMÈTRES",
                "credits": "CRÉDITS",
                "versions": "VERSIONS",

                # Screen Display
                "fullscreen": "PLEIN ÉCRAN",
                "windowed": "FENÊTRÉ",
                "music": "MUSIQUE",

                # Network
                "local": "LOCAL",
                "network": "EN RÉSEAU",
                "name": "NOM",
                "name_required": "Nom : requis !",
                "code": "CODE",
                "code_wrong" : "Code : Mauvais Code",
                "join": "REJOINDRE",
                "host": "HÉBERGER",
                "not_enough_players": "PAS ASSEZ DE JOUEURS",
                "lobby" : "SALON",
                "leaved": "QUITTER SALON",

                # AI
                "ai": "IA",
                "setting_ai": "PARAMÈTRES IA",
                "easy": "FACILE",
                "medium": "MOYEN",
                "hard": "DIFFICILE",

                # Game Mode
                "game_mode": "MODE DE JEU",
                "classic": "CLASSIQUE",
                "custom": "PERSONNALISÉ",
                "orientation": "ORIENTATION",
                "randomize": "ALÉATOIRE",

                # Board
                "board": "PLATEAU",
                "boards": "PLATEAUX",
                "number_of_boards": "NOMBRE DE PLATEAUX",

                # Player
                "players": "JOUEURS",
                "player": "JOUEUR",

                # Game Phase
                "placement": "PLACEMENT",
                "pick_a_disk": "TIRER UNE CARTE",
                "select_pawn": "SÉLECTIONNER UN PION",
                "move_pawn": "DÉPLACER LE PION",
                "pass_turn": "PASSER TOUR",
                "your_turn": "Ton tour",
                "waiting": "En attente",
                "eliminated" : "Éliminer",

                #Victory
                "victory" : "Victoire",
                "wins" : "A GAGNÉ"
            },

            "en": {
                # General
                "langage": "Langage",
                "country": "ENGLISH",
                "TPC": "TAUPE AND COMPANY",
                "back": "BACK",
                "quit": "MENU",
                "main_menu": "MAIN MENU",
                "exit": "EXIT",
                "yes": "YES",
                "no": "NO",
                "press_key_to_enter": "Press a key to enter...",
                "loading": "Loading",
                "set": "SET",
                "are_you_sure": "Are you sure ?",

                # Menu
                "play": "PLAY",
                "themes": "THEMES",
                "settings": "SETTINGS",
                "credits": "CREDITS",
                "versions": "VERSIONS",

                # Screen Display
                "fullscreen": "FULLSCREEN",
                "windowed": "WINDOWED",
                "music": "MUSIC",

                # Network
                "local": "LOCAL",
                "network": "NETWORK",
                "name": "NAME",
                "name_required": "Name : required",
                "code": "CODE",
                "code_wrong": "Code : Wrong Code",
                "join" : "JOIN",
                "host": "HOST",
                "not_enough_players": "Not enough players",
                "lobby": "LOBBY",
                "leaved": "LEAVE LOBBY",

                # AI
                "ai": "AI",
                "setting_ai": "AI SETTINGS",
                "easy": "EASY",
                "medium": "MEDIUM",
                "hard": "HARD",

                # Game Mode
                "game_mode": "GAME MODE",
                "classic": "CLASSIC",
                "custom": "CUSTOM",
                "orientation": "ORIENTATION",
                "randomize": "RANDOM",

                # Board
                "board": "BOARD",
                "boards": "BOARDS",
                "number_of_boards": "NUMBER OF BOARDS",

                # Player
                "players": "PLAYERS",
                "player": "PLAYER",

                # Game Phase
                "placement": "PLACEMENT",
                "pick_a_disk": "DRAW A CARD",
                "select_pawn": "SELECT A PAWN",
                "move_pawn": "MOVE PAWN",
                "pass_turn": "PASS TURN",
                "your_turn": "Your turn",
                "waiting": "Waiting",
                "eliminated": "Eliminated",

                # Victory
                "victory": "Victoiry",
                "wins": "WINS"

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
        langs = ["fr", "en"]
        current_index = langs.index(self.__lang)
        next_index = (current_index + 1) % len(langs)
        self.__lang = langs[next_index]

    def get_next_language_name(self):
        langs = ["fr", "en"]
        current_index = langs.index(self.__lang)
        next_index = (current_index + 1) % len(langs)
        return self._texts[langs[next_index]]["country"]