import socket
import random
import pygame
from network.server import LobbyServer
from network.client import LobbyClient
from ui.scenes.base_scene import BaseScene


class LobbyScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        self.__btn_texts_host = ["PLAY"]
        self.__btn_rects = []
        self.__btn_offsets_host = [0.0] * len(self.__btn_texts_host)

        self.__initialized = False
        self.__error_msg = None

    def update(self):
        if not self.__initialized:
            self.__initialized = True
            if self._director.get_host():
                self.start_host()
            else:
                self.start_join()

        client = self._director.get_network_client()
        if client and client.is_game_started():
            payload = client.get_start_payload()
            self._director.game_config.update({
                "players": len(payload["players"]),
                "mode": payload.get("mode", "classic"),
                "boards": payload.get("boards", 4),
                "rotations": payload.get("rotations", [0, 0, 0, 0]),
                "player_list": payload["players"],
                "client": client,
                "network": True
            })
            self._director.change_scene("game")

    def start_host(self):
        try:
            port = random.randint(58000, 60000)
            server = LobbyServer(port, self._director.game_config["players"])
            server.start()

            ip = server.get_local_ip()
            last_octet = ip.split(".")[-1]
            self._director.set_code(f"{last_octet}{port}")

            client = LobbyClient(ip, port, "HOST")
            client.connect()
            self._director.set_network_client(client)

        except Exception as e:
            pass

    def start_join(self):
        try:
            code = self._director.game_config.get("join_code", "")
            last_octet = code[:-5]
            port = int(code[-5:])

            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()

            base = ".".join(local_ip.split(".")[:3])
            ip = f"{base}.{last_octet}"

            print(f"[JOIN] IP reconstituée : {ip}:{port}")  # ← regarder ça

            client = LobbyClient(ip, port, "PLAYER")
            client.connect()
            self._director.set_network_client(client)

        except Exception as e:
            self.__error_msg = f"Erreur : {e}"
            print(f"[JOIN ERROR] {e}")

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.__btn_rects):
                if rect.collidepoint(mouse_pos):
                    if self._director.get_host() and i == 0:
                        client = self._director.get_network_client()
                        if client and client.can_play():
                            client.start_game(self._director.game_config)
                        else:
                            self.__btn_texts_host[0] = "Pas assez de joueurs"

            if self._back_rect.collidepoint(mouse_pos):
                self._director.set_host(False)
                self._director.set_network_client(None)
                self._director.set_code(None)
                self._director.change_scene("network")

    def draw(self, screen):
        self._utils.zoom_in_background(screen)

        code = self._director.get_code()
        title = f"LOBBY  {code}" if code else "LOBBY"
        self._utils.display_title(screen, title)

        client = self._director.get_network_client()

        if client:
            players = client.get_players()
            max_p = client.get_max_players()
            # Affiche les joueurs connectés
            font = self._ui_config.font_ui
            for i, name in enumerate(players):
                lbl = font.render(f"• {name}", True, (200, 200, 255))
                screen.blit(lbl, (screen.get_width() // 2 - 60, 280 + i * 30))

            count = font.render(f"{len(players)} / {max_p}", True, (150, 150, 180))
            screen.blit(count, count.get_rect(centerx=screen.get_width() // 2, top=240))

        if self.__error_msg:
            err = self._ui_config.font_ui.render(self.__error_msg, True, (255, 80, 80))
            screen.blit(err, err.get_rect(centerx=screen.get_width() // 2, top=500))

        if self._director.get_host():
            _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_texts_host, self.__btn_offsets_host, self._ui_config.font_btn)

        self.draw_back_btn(screen, "LEAVE")