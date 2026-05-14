import socket
import threading
import random
import pygame
from network.server import LobbyServer
from network.client import LobbyClient
from ui.scenes.base_scene import BaseScene


class NetworkScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__mode = "menu"
        self.__input_code = ""
        self.__input_name = ""
        self.__input_active = None
        self.__error_msg = None

        self.__host_name = None
        self.__server = None
        self.__client = None
        self.__code = None

        self.__btn_labels = ["NAME :", "HOST", "CODE : "]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * 3

        self.__play_rect = pygame.Rect(0, 0, 0, 0)
        self.__name_rect = pygame.Rect(0, 0, 0, 0)
        self.__btn_host_rect = pygame.Rect(0, 0, 0, 0)
        self.__btn_join_rect = pygame.Rect(0, 0, 0, 0)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if self.__mode == "menu":
                if self.__name_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__input_active = "name"

                if self.__btn_host_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    name = self.__input_name.strip()
                    if not name:
                        self.__error_msg = "Enter a username first"
                        return

                    self._director.set_player_name(name)
                    self.__host_name = name
                    self._director.set_host(True)
                    self._director.change_scene("mode")

                if self.__btn_join_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if self.__input_name.strip():
                        self.__input_active = "code"
                        self.__error_msg = None
                    else:
                        self.__error_msg = "Enter a username first"

            elif self.__mode == "lobby":
                if self.__play_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if self.__client and self.__client.can_play():
                        cfg = self._director.game_config
                        self.__client.start_game({
                            "mode": cfg.get("mode", "classic"),
                            "boards": cfg.get("boards", 4),
                            "rotations": cfg.get("rotations", [0, 0, 0, 0])
                        })
                    else:
                        self.__error_msg = "not enough players"

            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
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
                    self._director.change_scene("version")

        if event.type == pygame.KEYDOWN:
            if self.__input_active == "name":
                if event.key == pygame.K_BACKSPACE:
                    self.__input_name = self.__input_name[:-1]
                elif event.key == pygame.K_TAB or event.key == pygame.K_RETURN:
                    self.__input_active = None
                elif len(self.__input_name) < 9 and event.unicode.isprintable():
                    self.__input_name += event.unicode
                self.__btn_labels[0] = f"NAME : {self.__input_name}"

            elif self.__input_active == "code":
                if event.key == pygame.K_BACKSPACE:
                    self.__input_code = self.__input_code[:-1]
                elif event.key == pygame.K_RETURN and self.__input_code:
                    self.start_join()
                elif event.unicode.isdigit() and len(self.__input_code) < 10:
                    self.__input_code += event.unicode
                self.__btn_labels[2] = f"CODE : {self.__input_code}"

    def update(self):
        if self._director.get_host() and self.__mode == "menu" and self.__client is None:
            self.start_host()

        if self.__client:
            # Affiche l'erreur de connexion si le client se déconnecte
            if not self.__client.is_connected() and self.__mode == "lobby":
                self.__error_msg = self.__client.get_error() or "lost connection"
                self.__client = None
                self.__client = None
                self.__mode = "menu"
                self._director.set_host(False)

        if self.__client and self.__client.is_game_started():
            payload = self.__client.get_start_payload()
            self._director.game_config.update({
                "players": len(payload["players"]),
                "mode": payload.get("mode", "classic"),
                "boards": payload.get("boards", 4),
                "rotations": payload.get("rotations", [0, 0, 0, 0]),
                "player_list": payload["players"],
                "client": self.__client,
                "network": True
            })
            self._director.change_scene("game")

    def start_host(self):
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
        threading.Thread(target=self.do_join, daemon=True).start()

    def do_join(self):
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
                self.__error_msg = client.get_error() or "failed connection"
                return

            self.__client = client
            self.__mode = "lobby"
        except Exception as e:
            self.__error_msg = f"invalid code : {e}"

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "NETWORK" if self.__mode != "lobby" else f"LOBBY  {self.__code or ''}")

        # HOST or Join
        if self.__mode == "menu":
            _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)
            if len(self.__btn_rects) >= 3:
                self.__name_rect = self.__btn_rects[0]
                self.__btn_join_rect = self.__btn_rects[1]
                self.__btn_host_rect = self.__btn_rects[2]

        # Lobby
        elif self.__mode == "lobby" and self.__client:
            players = self.__client.get_players()
            max_p = self.__client.get_max_players()

            count = self._ui_config.font_ui.render(f"{len(players)} / {max_p}", True, (150, 150, 180))
            screen.blit(count, count.get_rect(centerx=screen.get_width() // 2, top=240))

            for i, name in enumerate(players):
                lbl = self._ui_config.font_ui.render(f"- {name}", True, (200, 200, 255))
                screen.blit(lbl, lbl.get_rect(centerx=screen.get_width() // 2, top=280 + i * 30))

            if self._director.get_host() and self.__client.can_play():
                self.__play_rect = pygame.Rect(0, 0, 200, 55)
                self.__play_rect.center = (screen.get_width() // 2, 500)
                pygame.draw.rect(screen, (0, 200, 0), self.__play_rect, border_radius=8)
                lbl = self._ui_config.font_btn.render("PLAY", True, (0, 0, 0))
                screen.blit(lbl, lbl.get_rect(center=self.__play_rect.center))
            else:
                self.__play_rect = pygame.Rect(0, 0, 0, 0)

        if self.__error_msg:
            err = self._ui_config.font_ui.render(self.__error_msg, True, (255, 80, 80))
            screen.blit(err, err.get_rect(centerx=screen.get_width() // 2, top=420))

        self.draw_back_btn(screen, "LEAVE" if self.__mode == "lobby" else "BACK")