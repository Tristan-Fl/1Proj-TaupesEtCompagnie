import socket
import threading
import json

from gameLogic.game_manager import GameManager

class LobbyServer:

    def __init__(self, port, max_players=4):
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
        try:
            self.__server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.__server.bind((self.__host, self.__port))
            self.__server.listen()
            self.__running = True
            threading.Thread(target=self.accept_loop, daemon=True).start()
        except OSError:
            raise

    def stop(self):
        self.__running = False
        try:
            self.__server.close()
        except:
            pass

    def accept_loop(self):
        while self.__running:
            try:
                conn, addr = self.__server.accept()
                threading.Thread(target=self.handle_client, args=(conn,), daemon=True).start()
            except OSError:
                break
            except Exception:
                continue

    def handle_client(self, conn):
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
        t = msg.get("type")

        if t == "join":
            with self.__lock:
                if len(self.__players) >= self.__max_players:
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
        action = msg.get("action")
        gm = self.__game_manager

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
        if not self.__game_manager:
            return
        try:
            gm = self.__game_manager

            players_disks = []
            for player in gm.get_players():
                disks = []
                for disk in player.get_disk_list():
                    disks.append({
                        "value": disk.get_value(),
                        "hidden": disk.is_hidden()
                    })
                players_disks.append(disks)

            selected = None
            if gm.get_selected_pawn() is not None:
                pawn = gm.get_selected_pawn()
                q, r, s = pawn.get_tile().get_qrs()
                selected = {"q": q, "r": r, "s": s}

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
                "players_eliminated": [p.is_eliminated() for p in gm.get_players()]
            })
        except Exception:
            pass

    def broadcast_lobby(self):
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
        try:
            conn.send((json.dumps(data) + "\n").encode())
        except Exception:
            pass

    def broadcast(self, data):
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

        try:
            self.broadcast_lobby()
        except Exception:
            pass

    @staticmethod
    def get_local_ip():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
        except Exception:
            return "127.0.0.1"
        finally:
            s.close()

    def get_port(self):
        return self.__port

    def get_players(self):
        return self.__players

    def is_game_started(self):
        return self.__game_started

    def is_running(self):
        return self.__running