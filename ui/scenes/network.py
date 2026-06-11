import socket
import threading
import random
import pygame
from network.server import LobbyServer
from network.client import LobbyClient
from ui.scenes.base_scene import BaseScene


class NetworkScene(BaseScene):
    """
    Multiplayer network scene.

    Allows players to host or join a multiplayer lobby
    using a generated connection code.

    The lobby displays connected players, game settings
    and allows the host to launch the game.

    Attributes:
        __cfg (dict): Reference to the game configuration.
        __cfg_ui: Reference to the UI configuration.

        __mode (str): Current scene mode ("menu" or "lobby").

        __input_code (str): Current entered lobby code.
        __input_name (str): Current entered player name.
        __input_active (str): Currently active input field.

        __error_msg (str): Current displayed error message.

        __host_name (str): Name of the lobby host.
        __server (LobbyServer): Current lobby server.
        __client (LobbyClient): Current lobby client.
        __code (str): Generated lobby code.

        __btn_labels (list): Labels for the menu buttons.
        __btn_rects (list): Button collision rectangles.
        __btn_offsets (list): Animation offsets for the buttons.
        __btn_colors (list): Current button text colors.

        __play_rect (pygame.Rect): Play button collision rectangle.
        __name_rect (pygame.Rect): Name input collision rectangle.
        __btn_host_rect (pygame.Rect): Host button collision rectangle.
        __btn_code_rect (pygame.Rect): Code input collision rectangle.
        __btn_join_rect (pygame.Rect): Join button collision rectangle.
        __player_btn_rect (pygame.Rect): Main lobby button collision rectangle.

        __btn_error_timer (dict): Timers for temporary error messages.

        __lobby_tab (str): Current lobby tab ("players" or "settings").

        __lobby_btn_offsets (list): Animation offsets for lobby buttons.
        __lobby_btn_colors (list): Lobby button colors.

        __tab_rect (pygame.Rect): Tab button collision rectangle.
        __tab_btn_labels (list): Labels for the tab switch button.
        __tab_btn_offsets (list): Animation offsets for the tab button.
        __tab_btn_colors (list): Tab button colors.

        __pawn_images (dict): Pawn preview images indexed by player color.
    """
    def __init__(self, director):
        """
        Initializes the network scene and all multiplayer UI elements.

        Loads pawn preview images, initializes menu/lobby states,
        network variables and interactive button data.

        Args:
            director: The director managing the navigation between scenes.
        """
        super().__init__(director)

        theme = self._director.game_config.get("theme", "DEFAULT")
        self._ui_config.apply_theme(theme)

        self.__cfg = self._director.game_config
        self.__cfg_ui = self._ui_config

        self.__mode = "menu"
        self.__input_code = ""
        self.__input_name = ""
        self.__input_active = None
        self.__error_msg = self._director.game_config.pop("network_error", None)

        self.__host_name = None
        self.__server = None
        self.__client = None
        self.__code = None

        self.__btn_labels = [f"{self._director.trad.get_ui_word('name')} :", f"{self._director.trad.get_ui_word('code')} :",
                             self._director.trad.get_ui_word('join'), self._director.trad.get_ui_word('host')]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * 4
        self.__btn_colors = [self.__cfg_ui.white_color_100] * 4

        self.__play_rect = pygame.Rect(self.__cfg_ui.black_color_0)
        self.__name_rect = pygame.Rect(self.__cfg_ui.black_color_0)
        self.__btn_host_rect = pygame.Rect(self.__cfg_ui.black_color_0)
        self.__btn_code_rect = pygame.Rect(self.__cfg_ui.black_color_0)
        self.__btn_join_rect = pygame.Rect(self.__cfg_ui.black_color_0)
        self.__player_btn_rect = pygame.Rect(self.__cfg_ui.black_color_0)

        self.__btn_error_timer = {}

        self.__lobby_tab = "players"
        self.__lobby_btn_offsets = [0.0]
        self.__lobby_btn_colors = [self.__cfg_ui.white_color_100]
        self.__tab_rect = pygame.Rect(self.__cfg_ui.black_color_0)
        self.__tab_btn_labels = ["SETTINGS" if self.__lobby_tab == "players" else "PLAYERS"]
        self.__tab_btn_offsets = [0.0]
        self.__tab_btn_colors = [self.__cfg_ui.white_color_100]

        self.__pawn_images = {}
        pawn_keys = {0: 'Red', 1: 'Blue', 2: 'Green', 3: 'Yellow'}
        for i, key in pawn_keys.items():
            path = self._utils.get_path(self._ui_config.asset_files[key])
            img = pygame.image.load(path).convert_alpha()
            self.__pawn_images[i] = img

    def handle_event(self, event):
        """
        Handles mouse and keyboard interactions on the scene.

        Allows entering a player name and a lobby code,
        hosting or joining a lobby, starting the game,
        switching lobby tabs and leaving the lobby.

        Keyboard interactions also handle text typing
        and code entry validation.

        Args:
            event (pygame.event): Pygame event to process.
        """
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if self.__mode == "menu":
                if self.__name_rect.collidepoint(event.pos):
                    self.__input_active = "name"

                if self.__btn_host_rect.collidepoint(event.pos):
                    name = self.__input_name.strip()
                    if not name:
                        self.__btn_labels[0] = self._director.trad.get_ui_word('name_required')
                        self.__btn_colors[0] = self._ui_config.error
                        self.__btn_error_timer[0] = pygame.time.get_ticks()
                        self.__input_active = "name"
                        return

                    self._director.set_player_name(name)
                    self.__host_name = name
                    self._director.set_host(True)
                    self._director.change_scene("mode")

                if self.__btn_code_rect.collidepoint(event.pos):
                    if self.__input_name.strip():
                        self.__input_active = "code"
                        self.__error_msg = None
                    else:
                        self.__btn_labels[0] = self._director.trad.get_ui_word('name_required')
                        self.__btn_colors[0] = self._ui_config.error
                        self.__btn_error_timer[0] = pygame.time.get_ticks()
                        self.__input_active = "name"

            elif self.__mode == "lobby":
                if self.__play_rect.collidepoint(event.pos):
                    if self.__client and self.__client.can_play():
                        self.__client.start_game({
                            "mode": self.__cfg.get("mode", "classic"),
                            "boards": self.__cfg.get("boards", 4),
                            "rotations": self.__cfg.get("rotations", [self.__cfg_ui.black_color_0])
                        })
                    else:
                        self.__error_msg = "not enough players"

                if self.__tab_rect.collidepoint(event.pos):
                    self.__lobby_tab = "settings" if self.__lobby_tab == "players" else "players"
                    return

            if self.__player_btn_rect.collidepoint(event.pos):
                players = self.__client.get_players() if self.__client else []
                max_p = self.__client.get_max_players() if self.__client else 0
                if len(players) >= max_p and self._director.get_host() and self.__client and self.__client.can_play():
                    self._director.set_start(True)
                    self.__client.start_game({
                        "mode": self.__cfg.get("mode", "classic"),
                        "boards": self.__cfg.get("boards", 4),
                        "rotations": self.__cfg.get("rotations", [self.__cfg_ui.black_color_0])
                    })

            if self.__btn_join_rect.collidepoint(event.pos):
                if not self.__input_name.strip():
                    self.__btn_labels[0] = self._director.trad.get_ui_word('name_required')
                    self.__btn_colors[0] = self._ui_config.error
                    self.__btn_error_timer[0] = pygame.time.get_ticks()
                    self.__input_active = "name"
                elif not self.__input_code.strip():
                    self.__btn_labels[1] = self._director.trad.get_ui_word('code_wrong')
                    self.__btn_colors[1] = self._ui_config.error
                    self.__btn_error_timer[1] = pygame.time.get_ticks()
                    self.__input_active = "code"
                else:
                    self._director.set_player_name(self.__input_name.strip())
                    self.start_join()


            if self._back_rect.collidepoint(event.pos):
                if self.__mode == "lobby":
                    if self.__server:
                        self.__server.stop()

                    if self.__client:
                        self.__client.disconnect()
                        self.__client = None

                    self.__server = None
                    self.__code = None
                    self.__mode = "menu"
                    self._director.set_host(False)
                else:
                    self._director.set_host(False)
                    self._director.game_config["network"] = False
                    self._director.change_scene("version")

        if event.type == pygame.KEYDOWN:
            if self.__input_active == "name":
                if event.key == pygame.K_BACKSPACE:
                    self.__input_name = self.__input_name[:-1]
                elif event.key == pygame.K_TAB or event.key == pygame.K_RETURN:
                    self.__input_active = None
                elif len(self.__input_name) < 9 and event.unicode.isprintable():
                    self.__input_name += event.unicode
                self.__btn_labels[0] = f"{self._director.trad.get_ui_word('name')} : {self.__input_name}"
                self.__btn_colors[0] = self._director.ui_config.white_color_100
                self.__btn_error_timer.pop(0, None)

            elif self.__input_active == "code":
                if event.key == pygame.K_BACKSPACE:
                    self.__input_code = self.__input_code[:-1]
                elif event.key == pygame.K_RETURN and self.__input_code:
                    self._director.set_player_name(self.__input_name.strip())
                    self.start_join()
                elif event.unicode.isdigit() and len(self.__input_code) < 10:
                    self.__input_code += event.unicode
                self.__btn_labels[1] = f"{self._director.trad.get_ui_word('code')} : {self.__input_code}"

    def update(self):
        """
        Updates the network scene state.

        Handles temporary error messages, host creation,
        connection state changes and synchronized game launching.
        """
        now = pygame.time.get_ticks()
        for idx, t in list(self.__btn_error_timer.items()):
            if now - t > 2500:
                if idx == 0:
                    self.__btn_labels[0] = f"{self._director.trad.get_ui_word('name')} : {self.__input_name}"
                elif idx == 1:
                    self.__btn_labels[1] = f"{self._director.trad.get_ui_word('code')} : {self.__input_code}"
                self.__btn_colors[idx] = self._director.ui_config.white_color_100
                del self.__btn_error_timer[idx]

        if self._director.get_host() and self.__mode == "menu" and self.__client is None:
            self.start_host()

        if self.__client:
            if (not self.__client.is_connected() or self.__client.is_kicked()) and self.__mode == "lobby":
                self.__error_msg = self.__client.get_error() or "host left"
                self.__client = None
                self.__mode = "menu"
                self._director.set_host(False)

        if self.__client and self.__client.is_game_started():
            payload = self.__client.get_start_payload()
            self._director.game_config.update({
                "players": len(payload["players"]),
                "mode": payload.get("mode", "classic"),
                "boards": payload.get("boards", 4),
                "rotations": payload.get("rotations", [self.__cfg_ui.black_color_0]),
                "player_list": payload["players"],
                "client": self.__client,
                "network": True
            })
            self._director.set_start(True)
            self._director.change_scene("game")

    def start_host(self):
        """
        Creates and starts a local multiplayer lobby server.

        Generates a random port, starts the server and automatically
        connects the local player as host.

        A unique connection code is generated from the local IP and port.
        """
        for _ in range(10):
            try:
                port = random.randint(58000, 60000)
                self.__server = LobbyServer(port, self._director.game_config["players"])
                self.__server.start()

                ip = self.__server.get_local_ip()
                last_octet = ip.split(".")[-1]
                self.__code = f"{last_octet}{port}"

                name = self._director.get_player_name() or "Host"
                self.__client = LobbyClient(ip, port, name)
                self.__client.connect()

                if not self.__client.is_connected():
                    self.__error_msg = self.__client.get_error()
                    self.__client = None
                    return

                self.__mode = "lobby"
                return


            except OSError:
                if self.__server:
                    self.__server.stop()
                continue

        self.__error_msg = "Unable to start the server"

    def start_join(self):
        """
        Starts the lobby connection process in a separate thread.
        """
        threading.Thread(target=self.do_join, daemon=True).start()

    def do_join(self):
        """
        Attempts to join an existing multiplayer lobby.

        Reconstructs the target IP address from the entered lobby code,
        then connects to the remote server.

        Displays an error message if the connection fails.
        """
        try:
            last_octet = self.__input_code[:-5]
            port = int(self.__input_code[-5:])

            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()

            base = ".".join(local_ip.split(".")[:3])
            ip = f"{base}.{last_octet}"

            name = self.__input_name.strip()
            client = LobbyClient(ip, port, name)
            client.connect(timeout=5)

            if not client.is_connected():
                self.__input_code = ""
                self.__btn_labels[1] = self._director.trad.get_ui_word('code_wrong')
                self.__btn_colors[1] = self._ui_config.error
                self.__btn_error_timer[1] = pygame.time.get_ticks()
                self.__input_active = "code"
                return

            self.__client = client
            self.__mode = "lobby"
        except Exception:
            self.__btn_labels[1] = self._director.trad.get_ui_word('code_wrong')
            self.__btn_colors[1] = self._ui_config.error
            self.__btn_error_timer[1] = pygame.time.get_ticks()
            self.__input_active = "code"

    def draw(self, screen):
        """
        Draw the entire network scene.

        Display the background, title, menu buttons,
        lobby information, temporary error messages
        and the back button depending on the current mode.

        Args:
            screen (pygame.Surface): Main rendering surface.
        """
        self._utils.zoom_in_background(screen, "BG_menu")
        self._utils.display_title(screen, self._director.trad.get_ui_word('network') if self.__mode != "lobby" else f"{self._director.trad.get_ui_word('lobby')}  {self.__code or ''}")

        if self.__mode == "menu":
            _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, colors=self.__btn_colors)

            if len(self.__btn_rects) >= 4:
                self.__name_rect = self.__btn_rects[0]
                self.__btn_code_rect = self.__btn_rects[1]
                self.__btn_join_rect = self.__btn_rects[2]
                self.__btn_host_rect = self.__btn_rects[3]

        elif self.__mode == "lobby" and self.__client:
            players = self.__client.get_players()
            max_p = self.__client.get_max_players()
            w, h = screen.get_size()

            is_full = len(players) >= max_p

            if is_full and self._director.get_host():
                main_label = self._director.trad.get_ui_word('play')
                main_color = self._ui_config.color_success
            elif self.__lobby_tab != "players":
                main_label = self._director.trad.get_ui_word('settings')
                main_color = self._director.ui_config.white_color_100
            else:
                main_label = f"{self._director.trad.get_ui_word('players')}  {len(players)} / {max_p}"
                main_color = self._director.ui_config.white_color_100

            if self.__lobby_tab == "players":
                sub_labels = [f"  {name}" for name in players]
                sub_colors = [self.__cfg_ui.player_colors[i] for i in range(len(players))]
            else:
                sub_labels = [
                    f"{self._director.trad.get_ui_word('game_mode')} : {self.__cfg.get('mode', 'classic').upper()}",
                    f"{self._director.trad.get_ui_word('boards')} : {self.__cfg.get('boards', 4)}"
                ]
                sub_colors = [self._director.ui_config.white_color_100] * len(sub_labels)

            all_labels = [main_label] + sub_labels
            all_colors = [main_color] + sub_colors

            if len(self.__lobby_btn_offsets) != len(all_labels):
                self.__lobby_btn_offsets = [0.0] * len(all_labels)

            btn_images = {}
            if self.__lobby_tab == "players":
                for i in range(len(players)):
                    if i in self.__pawn_images:
                        btn_images[i + 1] = self.__pawn_images[i]

            _, lobby_rects = self._utils.display_btn(screen, all_labels, self.__lobby_btn_offsets, self._ui_config.font_btn, colors=all_colors, images=btn_images)

            if lobby_rects:
                self.__player_btn_rect = lobby_rects[0]

            leave_y = h - self.__cfg_ui.btn_h - 30
            tab_y = leave_y - self.__cfg_ui.btn_h - 15
            start_y = int(h * self.__cfg_ui.spaceTilte)
            tab_btn_start = tab_y - start_y

            self.__tab_btn_labels = [self._director.trad.get_ui_word('settings') if self.__lobby_tab == "players" else self._director.trad.get_ui_word('players')]

            _, tab_rects = self._utils.display_btn(screen, self.__tab_btn_labels, self.__tab_btn_offsets, self._ui_config.font_btn, colors=self.__tab_btn_colors, btn_start=tab_btn_start)

            if tab_rects:
                self.__tab_rect = tab_rects[0]

        if self.__error_msg:
            err = self._ui_config.font_ui.render(self.__error_msg, True, self._ui_config.error)
            screen.blit(err, err.get_rect(centerx=screen.get_width() // 2, top=420))

        self.draw_back_btn(screen, self._director.trad.get_ui_word('leaved') if self.__mode == "lobby" else self._director.trad.get_ui_word('back'))