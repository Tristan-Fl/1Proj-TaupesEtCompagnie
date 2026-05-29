import socket
import threading
import json

from gameLogic.game_manager import GameManager

class LobbyServer:
    """
    Network server managing the lobby and the multiplayer game.

    Accepts TCP connections from clients, manages their integration into the lobby,
    orchestrate the launch of the game via GameManager and broadcasts the game state
    to all connected players.

    Communication uses JSON messages delimited by line breaks ('\n').
    Each client is managed in a dedicated thread.

    Attributes:
        __host (str): Server listening address (all interfaces: "0.0.0.0").
        __port (int): The server’s listening port.
        __max_players (int): Maximum number of players accepted in the lobby.
        __server (socket.socket): TCP server socket.
        __clients (list): List of connected client sockets.
        __players (list): List of players ({name, conn}) in the lobby.
        __running (bool): True as long as the server is listening.
        __game_started (bool): True if the game has been started.
        __start_payload (dict): Configuration sent to clients at startup.
        __game_manager (GameManager): Instance of the game manager, created at launch.
        __lock (threading.Lock): A lock protecting concurrent access to shared lists.
    """
    def __init__(self, port, max_players=4):
        """
        Initializes the server with the port and the maximum number of players.

        Args:
            port (int): The port on which the server will listen for connections.
            max_players (int): Maximum number of players allowed (default: 4).
        """
        # Listening on all network interfaces
        self.__host = "0.0.0.0"
        self.__port = port
        self.__max_players = max_players

        self.__server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

        self.__clients = []
        self.__players = []

        self.__running = False

        self.__game_started = False
        self.__start_payload = None

        self.__game_manager = None

        self.__lock = threading.Lock()

    def start(self):
        """
        Starts the server and initiates the connection acceptance loop.

        Configure the socket for address reuse, put it on listen
        and start accept_loop() in a daemon thread.

        Raises:
            OSError: If the port is already in use or inaccessible.
        """
        try:
            self.__server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.__server.bind((self.__host, self.__port))
            self.__server.listen()
            self.__running = True
            threading.Thread(target=self.accept_loop, daemon=True).start()
        except OSError:
            raise

    def stop(self):
        """
        Stop the server and close the listening socket.

        Does not affect already established client connections.
        """
        self.__running = False
        try:
            self.__server.close()
        except:
            pass

    def accept_loop(self):
        """
        Inbound connection acceptance loop (executed in a dedicated thread).

        For each new client, starts an independent handle_client() thread.
        Stops cleanly if the server socket closes (OSError).
        """
        while self.__running:
            try:
                conn, addr = self.__server.accept()
                threading.Thread(target=self.handle_client, args=(conn,), daemon=True).start()
            except OSError:
                break
            except Exception:
                continue

    def handle_client(self, conn):
        """
        Manages communication with a connected client (executed in a dedicated thread).

        Reads data continuously, reconstructs fragmented JSON messages via
        a buffer, and passes them to handle_message(). Call remove() at the
        disconnection of the client, whether clean or accidental.

        Args:
            conn (socket.socket): The client’s socket to manage.
        """
        buffer = ""
        try:
            while self.__running:
                try:
                    data = conn.recv(65535)
                except ConnectionResetError:
                    break
                if not data:
                    break

                buffer += data.decode("utf-8", errors="ignore")

                # Cut out the complete messages and keep the remaining fragment
                messages = buffer.split("\n")
                buffer = messages[-1]

                for line in messages[:-1]:
                    if not line.strip():
                        continue
                    try:
                        msg = json.loads(line)
                        self.handle_message(conn, msg)
                    except json.JSONDecodeError:
                        continue
                    except Exception:
                        continue

        except OSError:
            pass
        except Exception:
            pass

        finally:
            self.remove(conn)

    def handle_message(self, conn, msg):
        """
        Processes a JSON message received from a client and performs the corresponding action.

        Managed message types:
            `join` : Integrates the client into the lobby and broadcasts the status of the lobby.
            `start_game` : Launches the game with the provided configuration.
            `game_action` : Delegates the action to handle_game_action() and broadcasts the new state.

        Args:
            conn (socket.socket): Socket of the sending client.
            msg (dict): Deserialized JSON message.
        """
        t = msg.get("type")

        if t == "join":
            with self.__lock:
                if len(self.__players) >= self.__max_players:
                    # Full lobby: refuses login
                    try:
                        conn.close()
                    except OSError:
                        pass
                    return

                player_index = len(self.__players)
                self.__clients.append(conn)
                self.__players.append({"name": msg.get("name", "?"), "conn": conn})

            self.send(conn, {"type": "player_assignment", "player_index": player_index})
            self.broadcast_lobby()

        elif t == "start_game":
            if self.__game_started:
                return
            self.__game_started = True

            config = msg.get("config", {})
            game_mode = config.get("mode", "classic")
            n_boards = config.get("boards", 4)

            try:
                self.__game_manager = GameManager(game_mode, len(self.__players), n_boards, "network", 0)
            except Exception:
                self.__game_started = False
                return

            self.__start_payload = {
                "players": [p["name"] for p in self.__players],
                "mode": game_mode,
                "boards": n_boards,
                "rotations": config.get("rotations", [0, 0, 0, 0])
            }

            self.broadcast_lobby()
            self.broadcast_game_state()

        elif t == "game_action":
            if not self.__game_started or not self.__game_manager:
                return
            try:
                self.handle_game_action(msg)
                self.broadcast_game_state()
            except Exception:
                pass

    def handle_game_action(self, msg):
        """
        Translates a network action into an appeal on the GameManager.

        Supported Actions:

        - ``place``: Places a pawn on the tile at coordinates (q, r, s).
        - ``disk``: Reveals the disk to the given index.
        - ``select_pawn``: Selects the token on the tile at (q, r, s) coordinates.
        - ``move``: Moves the selected token to (q, r, s) and handles
          the phase transitions (special case, end of lap, grid change).
        - ``pass_turn``: Passes the current player's turn.

        Args:
            msg (dict): Deserialized action message containing at least one ``action`` field.
        """
        action = msg.get("action")
        gm = self.__game_manager

        player_index = msg.get("player_index")

        if player_index != gm.get_current_player().get_id():
            return

        if action == "place":
            tile = gm.find_tile_by_coords(msg["q"], msg["r"], msg["s"])
            if tile:
                gm.place_pawn(tile)

        elif action == "disk":
            gm.pick_disk(msg["index"])

        elif action == "select_pawn":
            tile = gm.find_tile_by_coords(msg["q"], msg["r"], msg["s"])
            if tile and tile.is_occupied():
                pawn = tile.get_pawn()
                gm.reset_to_select()
                gm.set_selected_tile(None)
                if gm.select_pawn(pawn):
                    gm.set_selected_tile(tile)

        elif action == "move":
            tile = gm.find_tile_by_coords(msg["q"], msg["r"], msg["s"])
            if tile:
                gm.move_pawn(tile)
                if gm.check_special_case(tile):
                    gm.set_selected_tile(None)
                elif gm.get_phase() == "END_TURN":
                    gm.end_turn()
                elif gm.get_phase() == "GRID_OVER":
                    gm.change_grid()

        elif action == "pass_turn":
            gm.pass_turn()

    def serialize_tiles(self):
        """
        Serializes all tiles on the board into a list of dictionaries.

        Each dictionary contains the axial coordinates of the tile,
        the identifier of the player occupying the square (or None), and its states
        (hole, special case).

        Returns:
            list: List of serialized tiles, empty in case of error.
        """
        result = []
        try:
            for tile in self.__game_manager.get_all_tiles_flat():
                q, r, s = tile.get_qrs()
                pawn = tile.get_pawn().get_player() if tile.is_occupied() else None
                result.append({
                    "q": q, "r": r, "s": s,
                    "pawn": pawn,
                    "hole": tile.get_hole(),
                    "special": tile.get_special()
                })
        except Exception:
            pass
        return result

    def broadcast_game_state(self):
        """
        Broadcasts the full state of the game to all connected clients.

        Includes tiles, current phase, active player, disk value,
        each player’s disks, the piece selected, the current level,
        the number of pieces and the elimination state of each player.

        Do not perform any action if the GameManager has not yet been initialized.
        """
        if not self.__game_manager:
            return
        try:
            gm = self.__game_manager

            # Serialize each player’s discs
            players_disks = []
            for player in gm.get_players():
                disks = []
                for disk in player.get_disk_list():
                    disks.append({
                        "value": disk.get_value(),
                        "hidden": disk.is_hidden()
                    })
                players_disks.append(disks)

            # Serialize the selected token if it exists
            selected = None
            if gm.get_selected_pawn() is not None:
                pawn = gm.get_selected_pawn()
                q, r, s = pawn.get_tile().get_qrs()
                selected = {"q": q, "r": r, "s": s}

            winner = gm.get_winner()

            self.broadcast({
                "type": "game_state",
                "tiles": self.serialize_tiles(),
                "phase": gm.get_phase(),
                "current_player": gm.get_current_player().get_id(),
                "disk_value": gm.get_disk_value(),
                "players_disks": players_disks,
                "selected_pawn": selected,
                "level": gm.get_current_level(),
                "players_pawns": [len(p.get_pawn_list()) for p in gm.get_players()],
                "players_eliminated": [p.is_eliminated() for p in gm.get_players()],
                "winner": winner.get_id() if winner else None
            })
        except Exception:
            pass

    def broadcast_lobby(self):
        """
        Broadcasts the lobby status to all connected clients.

        Includes player list, maximum number, start state
        and the configuration payload if the game has started.
        """
        try:
            self.broadcast({
                "type": "lobby",
                "players": [p["name"] for p in self.__players],
                "max_players": self.__max_players,
                "can_play": len(self.__players) >= self.__max_players,
                "game_started": self.__game_started,
                "start_payload": self.__start_payload
            })
        except Exception:
            pass

    @staticmethod
    def send(conn, data):
        """
        Sends a JSON message to a specific client.

        Args:
            conn (socket.socket): The recipient client’s socket.
            data (dict): Data to serialize and send.
        """
        try:
            conn.send((json.dumps(data) + "\n").encode())
        except Exception:
            pass

    def broadcast(self, data):
        """
        Sends a JSON message to all connected clients.

        Failed customers are automatically removed via remove().

        Args:
            data (dict): Data to be distributed to all customers.
        """
        encoded = (json.dumps(data) + "\n").encode("utf-8")
        dead = []
        with self.__lock:
            clients = list(self.__clients)
        for c in clients:
            try:
                c.send(encoded)
            except Exception:
                dead.append(c)
        for c in dead:
            self.remove(c)

    def remove(self, conn):
        """
        Remove a client from the lobby and deal with the consequences of their logout.

        If the game is in progress, notify all remaining clients and stop
        the server. If the disconnected client is the host (index 0) and the party
        has not started yet, expel all other clients and stop the server.
        Otherwise, simply update the lobby.

        Args:
            conn (socket.socket): The client’s socket to remove.
        """
        is_host = False
        player_name = None
        with self.__lock:
            for i, p in enumerate(self.__players):
                if p["conn"] == conn:
                    player_name = p["name"]
                    if i == 0:
                        is_host = True
                    self.__players.remove(p)
                    break
            if conn in self.__clients:
                self.__clients.remove(conn)
        try:
            conn.close()
        except OSError:
            pass

        if self.__game_started:
            # Current Party: notify all clients and close the server
            with self.__lock:
                clients = list(self.__clients)
            encoded = (json.dumps({"type": "kicked", "reason": f"{player_name} left the game"}) + "\n").encode("utf-8")
            for c in clients:
                try:
                    c.send(encoded)
                except:
                    pass
            self.stop()
            return

        if is_host:
            # The host left before it started: expel everyone.
            with self.__lock:
                clients = list(self.__clients)
            encoded = (json.dumps({"type": "kicked", "reason": "host left"}) + "\n").encode("utf-8")
            for c in clients:
                try:
                    c.send(encoded)
                except:
                    pass
            self.stop()
            return

        # Normal disconnection of a non-host player before the game
        try:
            self.broadcast_lobby()
        except Exception:
            pass

    @staticmethod
    def get_local_ip():
        """
        Returns the local IP address of the machine on the network.

        Uses a fake UDP connection to a public DNS to determine
        the network interface activates without actually sending any data.

        Returns:
            str: Local IP address, or "127.0.0.1" on error.
        """
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"
        finally:
            s.close()

    # -- GETTERS --

    def get_port(self):
        """
        Returns the server listener port.
        """
        return self.__port

    def get_players(self):
        """
        Returns the list of players in the lobby.
        """
        return self.__players

    def is_game_started(self):
        """
        Indicates whether the game has been started.
        """
        return self.__game_started

    def is_running(self):
        """
        Indicates whether the server is currently listening.
        """
        return self.__running