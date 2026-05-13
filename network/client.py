import socket
import threading
import json


class LobbyClient:

    def __init__(self, host, port, name):
        self.__host = host
        self.__port = port
        self.__name = name

        self.__socket = None
        self.__running = False

        self.__players = []
        self.__max_players = 0
        self.__can_play = False
        self.__player_index = None

        self.__game_started = False
        self.__start_payload = None
        self.__game_state = None

    def connect(self):
        self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.__socket.connect((self.__host, self.__port))

        self.__running = True

        threading.Thread(target=self.listen, daemon=True).start()

        self.send({
            "type": "join",
            "name": self.__name
        })

    def listen(self):
        buffer = ""

        while self.__running:
            try:
                data = self.__socket.recv(65535)
                if not data:
                    break

                buffer += data.decode()

                messages = buffer.split("\n")
                buffer = messages[-1]

                for line in messages[:-1]:
                    if not line.strip():
                        continue

                    try:
                        msg = json.loads(line)
                    except json.JSONDecodeError as e:
                        continue

                    self.handle_message(msg)

            except Exception as e:
                break

    def handle_message(self, msg):
        t = msg.get("type")

        if t == "lobby":
            self.__players = msg["players"]
            self.__max_players = msg["max_players"]
            self.__can_play = msg["can_play"]
            self.__game_started = msg.get("game_started", False)
            self.__start_payload = msg.get("start_payload")

        elif t == "player_assignment":
            self.__player_index = msg["player_index"]

        elif t == "game_state":
            self.__game_state = msg

    def start_game(self, game_config=None):
        self.send({"type": "start_game", "config": game_config or {}})

    def send_action(self, action, data=None):
        if data is None:
            data = {}

        packet = {
            "type": "game_action",
            "action": action,
            **data
        }

        self.send(packet)

    def disconnect(self):
        self.__running = False
        if self.__socket:
            self.__socket.close()

    def send(self, data):
        try:
            self.__socket.send((json.dumps(data) + "\n").encode())
        except Exception as e:
            pass

    def get_name(self):
        return self.__name

    def get_player_index(self):
        return self.__player_index

    def get_players(self):
        return self.__players

    def get_max_players(self):
        return self.__max_players

    def can_play(self):
        return self.__can_play

    def is_game_started(self):
        return self.__game_started

    def get_start_payload(self):
        return self.__start_payload

    def get_game_state(self):
        return self.__game_state

    def set_game_state(self, state):
        self.__game_state = state