import socket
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
        self.__error_msg = None

        self.__server = None
        self.__client = None
        self.__code = None

        self.__btn_labels = ["HOST", "JOIN"]
        self.__btn_rects = []
        self.__btn_offsets = [0.0] * 2

        self.__play_rect = pygame.Rect(0, 0, 0, 0)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if self.__mode == "menu":
                for label, rect in zip(self.__btn_labels, self.__btn_rects):
                    if rect.collidepoint(event.pos):
                        if label == "HOST":
                            self._director.set_host(True)
                            self._director.change_scene("mode")
                        elif label == "JOIN":
                            self.__mode = "join"

            elif self.__mode == "lobby":
                if self.__play_rect.collidepoint(event.pos):
                    if self.__client and self.__client.can_play():
                        cfg = self._director.game_config
                        self.__client.start_game({
                            "mode": cfg.get("mode", "classic"),
                            "boards": cfg.get("boards", 4),
                            "rotations": cfg.get("rotations", [0, 0, 0, 0])
                        })
                    else:
                        self.__error_msg = "Pas assez de joueurs"

            if self._back_rect.collidepoint(event.pos):
                if self.__mode == "join":
                    self.__mode = "menu"
                    self.__input_code = ""
                    self.__error_msg = None
                elif self.__mode == "lobby":
                    self.__client = None
                    self.__server = None
                    self.__code = None
                    self.__mode = "menu"
                    self._director.set_host(False)
                else:
                    self._director.set_host(False)
                    self._director.change_scene("version")

        if event.type == pygame.KEYDOWN and self.__mode == "join":
            if event.key == pygame.K_RETURN and self.__input_code:
                self.start_join()
            elif event.key == pygame.K_BACKSPACE:
                self.__input_code = self.__input_code[:-1]
            elif event.unicode.isdigit() and len(self.__input_code) < 10:
                self.__input_code += event.unicode

    def update(self):
        if self._director.get_host() and self.__mode == "menu" and self.__client is None:
            self.start_host()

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
        try:
            port = random.randint(58000, 60000)
            self.__server = LobbyServer(port, self._director.game_config["players"])
            self.__server.start()

            ip = self.__server.get_local_ip()
            last_octet = ip.split(".")[-1]
            self.__code = f"{last_octet}{port}"

            self.__client = LobbyClient(ip, port, "HOST")
            self.__client.connect()
            self.__mode = "lobby"

        except Exception as e:
            self.__error_msg = f"Erreur host : {e}"

    def start_join(self):
        try:
            last_octet = self.__input_code[:-5]
            port = int(self.__input_code[-5:])

            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()

            base = ".".join(local_ip.split(".")[:3])
            ip = f"{base}.{last_octet}"

            self.__client = LobbyClient(ip, port, "PLAYER")
            self.__client.connect()
            self.__mode = "lobby"

        except Exception as e:
            self.__error_msg = f"Code invalide : {e}"

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        self._utils.display_title(screen, "NETWORK" if self.__mode != "lobby" else f"LOBBY  {self.__code or ''}")

        if self.__mode == "menu":
            _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn)

        elif self.__mode == "join":
            txt = self._ui_config.font_phase.render(f"CODE : {self.__input_code}", True, (255, 255, 255))
            screen.blit(txt, txt.get_rect(center=(screen.get_width() // 2, 300)))

        elif self.__mode == "lobby" and self.__client:
            players = self.__client.get_players()
            max_p = self.__client.get_max_players()

            count = self._ui_config.font_ui.render(f"{len(players)} / {max_p}", True, (150, 150, 180))
            screen.blit(count, count.get_rect(centerx=screen.get_width() // 2, top=240))

            for i, name in enumerate(players):
                lbl = self._ui_config.font_ui.render(f"• {name}", True, (200, 200, 255))
                screen.blit(lbl, lbl.get_rect(centerx=screen.get_width() // 2, top=280 + i * 30))

            if self.__client.get_name() == "HOST" and self.__client.can_play():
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