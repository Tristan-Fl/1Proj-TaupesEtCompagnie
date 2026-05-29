import socket
import threading
import json


class LobbyClient:
    """
    Network client to join and interact with a game lobby.

    Manages the TCP connection to the server, receiving messages in the background
    via a dedicated thread, and maintains the status of the lobby and the current game.

    Communication with the server uses JSON messages delimited by
    line breaks (``'\\n'``).

    Attributes:
        __host (str): IP address or hostname of the server.
        __port (int): Port to connect to the server.
        __name (str): Player’s name in the lobby.
        __socket (socket): Active TCP socket, or None if not connected.
        __running (bool): True as long as the listener thread is active.
        __players (list): List of players currently in the lobby.
        __max_players (int): Maximum number of players allowed in the lobby.
        __can_play (bool): True if the game can be started.
        __player_index (int): Index assigned to this client by the server.
        __kicked (bool): True if the customer was kicked out of the lobby.
        __game_started (bool): True if the game has started.
        __start_payload (dict): Configuration data received at launch.
        __game_state (dict): Last game state received from the server.
        __last_known_state (dict): Last known game state (retained after reset).
        __connected (bool): True if the server connection is active.
        __error (str): Error message in case of connection problem.
        __lock (threading.Lock): A lock protecting concurrent access to shared attributes.
    """

    def __init__(self, host, port, name):
        """
        Initializes the client with connection settings.

        Args:
            host (str): IP address or hostname of the server.
            port (int): The server’s listening port.
            name (str): Player’s name displayed in the lobby.
        """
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
        """
        Establishes the TCP connection to the server and starts the listener thread.

        Automatically sends a message ``join` with the player’s name
        Once logged in. If that fails, the error is accessible via get_error().

        Args:
            timeout (int): Maximum connection time in seconds (default: 5).
        """
        try:
            self.__socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.__socket.settimeout(timeout)
            self.__socket.connect((self.__host, self.__port))
            # Disable the timeout after login
            self.__socket.settimeout(None)

            self.__running = True
            self.__connected = True

            # Disable the timeout after login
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
        """
        Listens continuously to incoming messages from the server (executed in a dedicated thread).

        Uses a buffer to potentially piece together JSON messages
        fragmented. Each message is delimited by a line feed and transmitted
        to handle_message(). Stops the thread in case of a logout or network error.
        """
        buffer = ""

        while self.__running:
            try:
                data = self.__socket.recv(65535)
                if not data:
                    # The server closed the connection properly.
                    with self.__lock:
                        self.__connected = False
                        self.__error = "disconnected from the server"
                    self.__running = False
                    break

                buffer += data.decode()

                # Cut out the complete messages (delimited by '\n') and keep the remaining fragment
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
        """
       Processes a JSON message received from the server and updates the state of the client.

       Managed message types:

        - ``lobby``: Updates the player list and lobby state.
        - ``player_assignment``: Saves the index assigned to this client.
        - ``game_state``: Updates the current game state and last known state.
        - ``kicked``: Marks the customer as expelled and disconnects.

       Args:
           msg (dict): Deserialized JSON message received from server.
       """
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
        """
        Sends a game launch request to the server.

        Args:
            game_config (dict): Configuration of the game to be transmitted.
                A blank dictionary is sent if None.
        """
        self.send({"type": "start_game", "config": game_config or {}})

    def send_action(self, action, data=None):
        """
        Sends a game action to the server.

        Args:
            action (str): Identifier of the action (e.g. "place_pawn", "pick_disk").
            data (dict): Data related to the action. Empty by default.
        """
        if data is None:
            data = {}

        packet = {
            "type": "game_action",
            "player_index": self.__player_index,
            "action": action,
            **data
        }

        self.send(packet)

    def disconnect(self):
        """
        Ferme proprement la connexion au serveur.

        Arrête le thread d'écoute et ferme le socket. Ne lève pas d'exception
        si la fermeture échoue.
        """
        self.__running = False
        self.__connected = False
        try:
            if self.__socket:
                self.__socket.close()
        except OSError:
            pass

    def send(self, data):
        """
        Sérialise et envoie un message JSON au serveur.

        Chaque message est suivi d'un saut de ligne comme délimiteur.
        Ignore l'envoi si le client n'est pas connecté, sauf pour le message ``join``.

        Args:
            data (dict): Données à envoyer, sérialisées en JSON.
        """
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

    # -- GETTERS / SETTERS --

    def is_connected(self):
        """
        Indicates whether the client is currently connected to the server.
        """
        return self.__connected

    def get_error(self):
        """
        Returns the last network error message, or None if none.
        """
        return self.__error

    def get_name(self):
        """
        Returns the player’s name in the lobby.
        """
        return self.__name

    def get_player_index(self):
        """
        Returns the index assigned to this client by the server.
        """
        return self.__player_index

    def get_players(self):
        """
        Returns the list of players currently in the lobby.
        """
        return self.__players

    def get_max_players(self):
        """
        Returns the maximum number of players allowed in the lobby.
        """
        return self.__max_players

    def is_kicked(self):
        """
        Indicates whether the customer was kicked out of the lobby.
        """
        return self.__kicked

    def can_play(self):
        """
        Indicates whether the game can be started from the lobby.
        """
        return self.__can_play

    def is_game_started(self):
        """
        Indicates whether the game has started.
        """
        return self.__game_started

    def get_start_payload(self):
        """
        Returns the configuration data received at the start of the game.
        """
        return self.__start_payload

    def get_game_state(self):
        """
        Returns the last game state received from the server.
        """
        return self.__game_state

    def set_game_state(self, state):
        """
        Overrides the current game state manually.
        """
        self.__game_state = state

    def get_last_known_state(self):
        """
        Returns the last known game state, even after resetting game_state.
        """
        return self.__last_known_state