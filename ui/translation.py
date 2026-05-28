class Translation:
    """
    Translation manager for the user interface.

    Stores all translated texts used by the game
    and allows switching between available languages.

    Attributes:
        __lang (str): Current selected language.
        __texts (dict): User interface translations by language.
        __credits (dict): Credits screen translations by language.
    """
    def __init__(self):
        """
        Initializes the translation manager with French as default language.

        Loads the user interface translations and the credits translations.
        """
        self.__lang = "fr"
        self.__texts = self._texts = {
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
                "press_key_to_enter": "Pressez une touche pour continuer...",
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
                "name_required": "NOM : REQUIS !",
                "code": "CODE",
                "code_wrong" : "CODE : MAUVAIS CODE",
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
                "eliminated" : "Éliminé",

                #Victory
                "victory" : "Victoire",
                "wins" : "A GAGNÉ",

                # GUIDE
                "after" : "SUIVANT",
                "before" : "PRECEDENT",

            },
            "en": {
                # General
                "langage": "Langage",
                "country": "ENGLISH",
                "TPC": "MOLES AND COMPANY",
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
                "pick_a_disk": "PICK A DISK",
                "select_pawn": "SELECT PAWN",
                "move_pawn": "MOVE PAWN",
                "pass_turn": "PASS TURN",
                "your_turn": "YOUR TURN",
                "waiting": "Waiting",
                "eliminated": "Eliminated",

                # Victory
                "victory": "Victoiry",
                "wins": "WINS",

                # GUIDE
                "after" : "NEXT",
                "before" : "LAST",

            },
        }
        self.__credits = {
            "fr": {
                "original_game": "Jeu d'origine",
                "tpc": "Moles et Compagnie",
                "edited_by": "Édité par",
                "customers": "Client",
                "adaptation": "Adaptation du jeu de société au format numérique",
                "team": "Équipe",
                "project_leader": "Chef de projet",
                "game_logique": "Logique du jeu",
                "director_ui": "Directeur artistique",
                "song_designer": "Concepteur sonore",
                "graphique_designer": "Graphiste",
                "network": "Réseau",
                "ai": "Intelligence artificielle",
                "translation": "Traduction et localisation",
                "technical_stack": "Stack technique",

                "language_engine": "Langage & moteur",
                "hexagonal_grids": "Grilles hexagonales",
                "homemade_algorithm": "Algorithme maison (sans bibliothèque externe)",
                "tcp_sockets": "Sockets TCP (bibliothèque standard Python)",
                "versioning": "Gestion de versions",
                "documentation": "Documentation",

                "graphical_themes": "Thèmes graphiques",
                "default_theme": "DÉFAUT",
                "classic_taupes": "Taupes classiques",
                "agents": "AGENTS",
                "spies": "Espions",

                "award": "Remerciements",
                "visual_assets": "Ressources visuelles",
                "official_rules": "Règles officielles",
                "sound_effects": "Effets sonores obtenus sur",
                "beta_testers": "& tous les bêta-testeurs",

                "school_project_1": "Ce projet scolaire de 6 mois a été réalisé dans le cadre",
                "school_project_2": "d'une évaluation de progression de niveau durant l'année",
                "school_project_3": "universitaire 2025–2026. Tous les droits de propriété",
                "school_project_4": "intellectuelle liés à cette œuvre appartiennent à ses auteurs.",
                "school_project_5": "Elle ne peut en aucun cas être copiée, reproduite",
                "school_project_6": "ou réutilisée."
            },
            "en": {
                "original_game": "Original game",
                "tpc": "Moles and Company",
                "edited_by": "Edited by",
                "customers": "Client",
                "adaptation": "Adaptation of the board game into digital format",
                "team": "Team",
                "project_leader": "Project manager",
                "game_logique": "Game logic",
                "director_ui": "Art director",
                "song_designer": "Sound designer",
                "graphique_designer": "Graphic designer",
                "network": "Networking",
                "ai": "Artificial intelligence",
                "translation": "Translation and localization",
                "technical_stack": "Technical stack",

                "language_engine": "Language & engine",
                "hexagonal_grids": "Hexagonal grids",
                "homemade_algorithm": "Custom algorithm (without external library)",
                "tcp_sockets": "TCP sockets (Python standard library)",
                "versioning": "Version control",
                "documentation": "Documentation",

                "graphical_themes": "Graphical themes",
                "default_theme": "DEFAULT",
                "classic_taupes": "Classic Moles",
                "agents": "AGENTS",
                "spies": "Spies",

                "award": "Acknowledgements",
                "visual_assets": "Visual assets",
                "official_rules": "Official rules",
                "sound_effects": "Sound effects obtained from",
                "beta_testers": "& all beta testers",

                "school_project_1": "This 6-month school project was carried out as part",
                "school_project_2": "of a skills assessment during the",
                "school_project_3": "2025–2026 academic year. All intellectual property rights",
                "school_project_4": "related to this work belong to its authors. It may not",
                "school_project_5": "under any circumstances be copied, reproduced,",
                "school_project_6": "or reused."
            }
        }

    def set_language(self, lang):
        """
        Changes the current language.

        The language is changed only if it exists
        in the available translations.

        Args:
            lang (str): Language code to set.
        """
        if lang in self.__texts:
            self.__lang = lang

    def get_language(self):
        """
        Returns the current selected language code.

        Returns:
            str: Current language code (e.g. ``"fr"``, ``"en"``).
        """
        return self.__lang

    def get_ui_word(self, key):
        """
        Returns a translated user interface word.

        Args:
            key (str): Translation key to retrieve.

        Returns:
            str: Translated text corresponding to the key.
        """
        if key in self.__texts[self.__lang]:
            return self.__texts[self.__lang][key]
        return print(f"Error Loading Word {key}")

    def get_credit_trans(self,key):
        """
        Returns a translated credits text.

        Args:
            key (str): Credits translation key to retrieve.

        Returns:
            str: Translated text corresponding to the key.
        """
        if key in self.__credits[self.__lang]:
            return self.__credits[self.__lang][key]
        return print(f"Error Loading Word {key}")

    def next_langage(self):
        """
        Switches to the next available language.

        The language switches between French and English.
        """
        langs = ["fr", "en"]
        current_index = langs.index(self.__lang)
        next_index = (current_index + 1) % len(langs)
        self.__lang = langs[next_index]

    def get_next_language_name(self):
        """
        Returns the display name of the next available language.

        Returns:
            str: Name of the next language.
        """
        langs = ["fr", "en"]
        current_index = langs.index(self.__lang)
        next_index = (current_index + 1) % len(langs)
        return self._texts[langs[next_index]]["country"]