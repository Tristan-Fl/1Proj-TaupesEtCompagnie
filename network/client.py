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
        self.__kicked = False

        self.__game_started = False
        self.__start_payload = None
        self.__game_state = None
        self.__last_known_state = None

        self.__connected = False
        self.__error = None

        self.__lock = threading.Lock()

    def connect(self, timeout=5):
        try:
            self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.__socket.settimeout(timeout)
            self.__socket.connect((self.__host, self.__port))
            self.__socket.settimeout(None)

            self.__running = True
            self.__connected = True

            threading.Thread(target=self.listen, daemon=True).start()
            self.send({"type": "join", "name": self.__name})

        except socket.timeout:
            self.__error = "Connection timeout - checks the code"
            self.__connected = False

        except ConnectionRefusedError:
            self.__error = "Connection refused - the host is not ready"
            self.__connected = False

        except OSError:
            self.__error = f"Network error: wrong code"
            self.__connected = False

    def listen(self):
        buffer = ""

        while self.__running:
            try:
                data = self.__socket.recv(65535)
                if not data:
                    with self.__lock:
                        self.__connected = False
                        self.__error = "disconnected from the server"
                    self.__running = False
                    break

                buffer += data.decode()

                messages = buffer.split("\n")
                buffer = messages[-1]

                for line in messages[:-1]:
                    if not line.strip():
                        continue
                    try:
                        msg = json.loads(line)
                        self.handle_message(msg)
                    except json.JSONDecodeError:
                        continue
                    except Exception:
                        continue

            except socket.timeout:
                continue
            except OSError:
                with self.__lock:
                    self.__connected = False
                    self.__error = "lost connection"
                self.__running = False
                break
            except Exception:
                with self.__lock:
                    self.__connected = False
                    self.__error = "unexpected error"
                self.__running = False
                break

    def handle_message(self, msg):
        try:
            t = msg.get("type")

            if t == "lobby":
                with self.__lock:
                    self.__players = msg.get("players", [])
                    self.__max_players = msg.get("max_players", 0)
                    self.__can_play = msg.get("can_play", False)
                    self.__game_started = msg.get("game_started", False)
                    self.__start_payload = msg.get("start_payload")

            elif t == "player_assignment":
                with self.__lock:
                    self.__player_index = msg.get("player_index")

            elif t == "game_state":
                with self.__lock:
                    self.__game_state = msg
                    self.__last_known_state = msg

            elif t == "kicked":
                with self.__lock:
                    self.__kicked = True
                    self.__connected = False
                    self.__error = msg.get("reason", "host left")

        except Exception:
            pass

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
        self.__connected = False
        try:
            if self.__socket:
                self.__socket.close()
        except OSError:
            pass

    def send(self, data):
        if not self.__connected and data.get("type") != "join":
            return
        try:
            self.__socket.send((json.dumps(data) + "\n").encode("utf-8"))
        except OSError:
            with self.__lock:
                self.__connected = False
                self.__error = "lost connection"
            self.__running = False
        except Exception:
            pass

    def is_connected(self):
        return self.__connected

    def get_error(self):
        return self.__error

    def get_name(self):
        return self.__name

    def get_player_index(self):
        return self.__player_index

    def get_players(self):
        return self.__players

    def get_max_players(self):
        return self.__max_players

    def is_kicked(self):
        return self.__kicked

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

    def get_last_known_state(self):
        return self.__last_known_state