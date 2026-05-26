import math
import os
import pygame

from ui.game_drawers.board_renderer import BoardRenderer
from ui.scenes.base_scene import BaseScene
from ui.hex_render import HexRenderer
from gameLogic.game_manager import GameManager
from ui.game_drawers.ui_renderer import UIRenderer

class GameScene(BaseScene):
    """
    Scène principale du jeu qui gère le rendu de la grille hexagonale,
    les interactions des joueurs, les phases de jeu et l'UI latérale.
    Hérite de BaseScene pour accéder au director, à la config UI et aux utilitaires.
    """

    def __init__(self, director):
        super().__init__(director)

        # Image de fond sous le plateau
        bg_path = self._utils.get_path(self._ui_config.asset_files['BG_game'])
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None

        bg_player_path = self._utils.get_path(self._ui_config.asset_files['BG_player'])
        self.__bg_player = pygame.image.load(bg_player_path).convert_alpha() if os.path.isfile(bg_player_path) else None

        bg_widgets_path = self._utils.get_path(self._ui_config.asset_files['BG_widgets'])
        self.__bg_widgets = pygame.image.load(bg_widgets_path).convert_alpha() if os.path.isfile(
            bg_widgets_path) else None

        icon_quit_path = self._utils.get_path(self._ui_config.asset_files['quit'])
        self.__icon_quit = pygame.image.load(icon_quit_path).convert_alpha() if os.path.isfile(icon_quit_path) else None

        icon_settings_path = self._utils.get_path(self._ui_config.asset_files['set'])
        self.__icon_settings = pygame.image.load(icon_settings_path).convert_alpha() if os.path.isfile(icon_settings_path) else None

        # Configuration de la partie (transmise par le director)
        cfg = director.game_config
        self.__n_players = cfg.get("players")
        self.__game_mode = cfg.get("mode")
        self.__n_boards = cfg.get("boards") or 4
        self.__rotations = cfg.get("rotations", [self._director.ui_config.black_color_0])
        self.__version = cfg.get("version")
        self.__level_ai = cfg.get("ai")
        self.__ai_timer = 0
        self.__ai_delay = 20

        self.__network = self._director.game_config.get("network", False)

        self.__client = self._director.game_config.get("client")

        self.__player_names = cfg.get("player_list", [f"{self._director.trad.get_ui_word('player')} {i + 1}" for i in range(self.__n_players)])
        # Zone cliquable du bouton QUIT
        self.__quit_rect = pygame.Rect(6, (self._ui_config.header_h - 36) // 2, 36, 36)
        self.__set_rect = pygame.Rect(6 + 36 + 8, (self._ui_config.header_h - 36) // 2 , 36, 36)

        # Logique de jeu
        self.__gameManager = GameManager(self.__game_mode, self.__n_players, self.__n_boards, self.__version, self.__level_ai)
        self.__all_tiles = self.__gameManager.get_all_tiles_flat() # Liste plate de toutes les tuiles

        # Rendu hexagonal
        self.__hex = HexRenderer(self._director)
        self.__hex_size = 35 # Rayon d'un hexagone en pixels (recalculé au layout)
        self.__offset_x = 0 # Décalage de centrage X de la grille
        self.__offset_y = 0 # Décalage de centrage Y de la grille
        self.__current_board = 0 # Index du plateau actuellement affiché
        self.__last_grid_rect = None # Cache : évite de recalculer le layout si la zone n'a pas changé
        self.__bg_hex_image = None # Image de fond du plateau (chargée et rotée dynamiquement)
        self.__bg_hex_pos = (0, 0)

        # Assets graphiques
        self.__IMAGES_ORIG = {}
        self.__IMAGES = {}

        # État UI
        self.__disk_rects = [] # Liste de (Rect, index) pour la détection de clic sur les disques
        self.__pass_turn_rect = pygame.Rect(self._director.ui_config.black_color_0) # Bouton PASS TURN (positionné au draw)
        self.__show_quit_confirm = False # Affiche ou non la popup de confirmation de quitte
        self.__confirm_yes_rect = pygame.Rect(self._director.ui_config.black_color_0)
        self.__confirm_no_rect = pygame.Rect(self._director.ui_config.black_color_0)

        # "Your turn" alternative
        self.__blink_timer = 0
        self.__blink_visible = True

        self.__lbl = pygame.font.Font(None, 20).render(self._director.trad.get_ui_word('board'), True, self._ui_config.game_progress_on)

        self.__ui = UIRenderer(
            director,
            self.__gameManager,
            self.__IMAGES,
            self.__bg_widgets,
            self.__bg_player,
            self.__icon_quit,
            self.__icon_settings,
            self.__player_names,
            self.__n_boards
        )
        self.__board_renderer = BoardRenderer(
            director = self._director,
            game_manager = self.__gameManager,
            hex_renderer = self.__hex,
            all_tiles = self.__all_tiles,
            images = self.__IMAGES,
            images_orig = self.__IMAGES_ORIG,
            rotations = self.__rotations,
            n_players = self.__n_players
        )

    # Logique de phase
    def process_phase(self, mouse_pos):
        """
        Autorise le clic de la souris à l'action correspondant à la phase de jeu.
        Chaque phase a sa propre logique d'interaction avec la grille ou les disques.
        (Penser à faire le lien avec les placements pour que la doc soit plus sympa)
        """
        gm = self.__gameManager

        if gm.get_current_player().get_is_ai() and self.__version == "ai":
            gm.play_ai_turn()
            return

        if self.__network and self.__client:

            if self.__client.get_player_index() != gm.get_current_player().get_id():
                return

            tile = self.get_click_tile(mouse_pos)

            if gm.get_phase() == "PLACEMENT":
                if tile:
                    self.__client.send_action("place", {
                        "q": tile.get_qrs()[0],
                        "r": tile.get_qrs()[1],
                        "s": tile.get_qrs()[2]
                    })

            elif gm.get_phase() == "WAIT_DISK":
                disk = self.handle_disk_click(mouse_pos)
                if disk and disk.is_hidden():
                    disks = gm.get_current_player().get_disk_list()
                    index = next((i for i, d in enumerate(disks) if d == disk), None)
                    if index is not None:
                        self.__client.send_action("disk", {"index": index})

            elif gm.get_phase() == "SELECT_PAWN":
                if tile and tile.is_occupied():
                    self.__client.send_action("select_pawn", {
                        "q": tile.get_qrs()[0],
                        "r": tile.get_qrs()[1],
                        "s": tile.get_qrs()[2]
                    })

            elif gm.get_phase() == "MOVE":
                if tile and tile.is_occupied():
                    pawn = tile.get_pawn()

                    if pawn.get_player() == gm.get_current_player().get_id():
                        self.__client.send_action("select_pawn", {
                            "q": tile.get_qrs()[0],
                            "r": tile.get_qrs()[1],
                            "s": tile.get_qrs()[2]
                        })
                    return
                if tile:
                    self.__client.send_action("move", {
                        "q": tile.get_qrs()[0],
                        "r": tile.get_qrs()[1],
                        "s": tile.get_qrs()[2]
                    })

        else:
            tile = self.get_click_tile(mouse_pos)

            if gm.get_phase() == "PLACEMENT":
                if tile:
                    if not gm.place_pawn(tile):
                        gm.set_selected_tile(tile)
                    else:
                        gm.set_selected_tile(None)
                        self._director.audio.play_sfx("place")

            elif gm.get_phase() == "WAIT_DISK":
                disk = self.handle_disk_click(mouse_pos)

                if disk and disk.is_hidden():
                    disks = gm.get_current_player().get_disk_list()
                    index = next((i for i, d in enumerate(disks) if d == disk), None)
                    gm.pick_disk(index)

            elif gm.get_phase() == "SELECT_PAWN":
                if tile and tile.is_occupied():
                    selected = gm.select_pawn(tile.get_pawn())
                    self._director.audio.play_sfx("click")
                    gm.set_selected_tile(tile if selected else None)

            elif gm.get_phase() == "MOVE":
                if tile and tile.is_occupied():
                    pawn = tile.get_pawn()

                    if pawn.get_player() == gm.get_current_player().get_id():
                        gm.reset_to_select()
                        gm.set_selected_tile(None)

                        if gm.select_pawn(pawn):
                            gm.set_selected_tile(tile)
                        return

                if tile:
                    if gm.move_pawn(tile):
                        if tile.get_special():
                            self._director.audio.play_sfx("special")
                        elif tile.get_hole():
                            self._director.audio.play_sfx("hole")
                        else:
                            self._director.audio.play_sfx("move")

                        if not gm.check_special_case(tile):
                            gm.set_selected_tile(None)
                            gm.end_turn()

    def on_resume(self):
        if self.__network and self.__client:
            self.__last_grid_rect = None
            state = self.__client.get_last_known_state()
            if state:
                self._apply_game_state(state)

    def handle_disk_click(self, mouse_pos):
        """
        Retourne le disque cliqué par le joueur dans le panneau latéral,
        ou None si aucun disque n'est sous la souris.
        """
        disks = self.__gameManager.get_current_player().get_disk_list()
        for rect, i in self.__disk_rects:
            if rect.collidepoint(mouse_pos):
                self._director.audio.play_sfx("disk")
                return disks[i]
        return None

    def get_click_tile(self, mouse_pos):
        """
        Retourne la tuile la plus proche du clic, si elle est dans le rayon d'un hexagone.
        Algorithme distance euclidienne au carré vers chaque centre de tuile.
        """
        best, closest = 10 ** 18, None
        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()
            cx, cy = self.__board_renderer.px(q, r)
            d = self._utils.dist2(mouse_pos, (cx, cy))
            if d < best:
                best, closest = d, tile
        if closest and best < self.__hex_size ** 2:
            return closest
        return None

    # Événements et mise à jour
    def handle_event(self, event):
        """Gestion des interactions pour les clics de souris et la touche Échap."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Si le popup de confirmation est ouverte, on intercepte tous les clics
            if self.__show_quit_confirm:
                if self.__confirm_yes_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    if self.__network and self.__client:
                        self.__client.disconnect()
                    self._director.set_start(False)
                    if self._director.get_host():
                        self._director.change_scene("network")
                    else:
                        self._director.change_scene("main")
                elif self.__confirm_no_rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__show_quit_confirm = False
                return

            if self.__quit_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self.__show_quit_confirm = True
                return

            if self.__set_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("settings")
                return
            if self.__pass_turn_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                if self.__network and self.__client:
                    self.__client.send_action("pass_turn")
                else:
                    self.__gameManager.pass_turn()
                return

            self.process_phase(event.pos)

        # Échap toggle du popup de quitte
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.__show_quit_confirm = not self.__show_quit_confirm

    def update(self):
        """
        Appelé chaque frame avant le draw.
        Détecte les transitions de phase critiques :
        - GAME_OVER : passage à la scène de victoire
        - GRID_OVER : changement de plateau et réinitialisation du layout
        """
        if self.__version == "ai" and self.__gameManager.get_current_player().get_is_ai():
            self.__ai_timer += 1

            if self.__ai_timer >= self.__ai_delay:
                self.__ai_timer = 0
                self.process_phase(None)

        # Effet "Your turn"
        self.__blink_timer += 1
        if self.__blink_timer >= 30:  # 30 frames (0.5s à 60fps)
            self.__blink_timer = 0
            self.__blink_visible = not self.__blink_visible

        gm = self.__gameManager

        if self.__network and self.__client:
            if not self.__client.is_connected() or self.__client.is_kicked():
                error = self.__client.get_error() or "a player left the game"
                self._director.game_config["network_error"] = error
                self._director.set_start(False)
                self._director.change_scene("network")
                return

            state = self.__client.get_game_state()
            if state:
                self._apply_game_state(state)
                self.__client.set_game_state(None)

        if not self.__network:
            if gm.get_phase() == "PLACEMENT":
                for player in gm.get_players():
                    for disk in player.get_disk_list():
                        disk.reveal()


        if gm.get_phase() == "GRID_OVER":
            # Tente de passer au plateau suivant
            if gm.change_grid():
                self.__all_tiles = gm.get_all_tiles_flat()
                self.__last_grid_rect = None # Force le recalcul du layout au prochain draw
                if gm.get_phase() != "GAME_OVER":
                    gm.set_phase("WAIT_DISK") # Le joueur doit piocher un disque sur le nouveau plateau

    def _apply_game_state(self, state):
        gm = self.__gameManager

        self.__all_tiles = gm.get_all_tiles_flat()
        self.__last_grid_rect = None

        gm.set_phase(state["phase"])
        gm.set_current_player_index(state["current_player"])
        gm.set_disk_value(state.get("disk_value"))

        server_level = state.get("level")
        max_level = self.__gameManager.get_n_boards() + 1

        if server_level and server_level != gm.get_current_level() and server_level < max_level:
            gm.reload_grid_for_level(server_level)
            self.__all_tiles = gm.get_all_tiles_flat()
            self.__last_grid_rect = None

        for tile_data in state["tiles"]:
            tile = gm.find_tile_by_coords(tile_data["q"], tile_data["r"], tile_data["s"])
            if tile is None:
                continue

            tile.remove_pawn()

            if tile_data["hole"]:
                tile.set_hole()
            else:
                tile.remove_hole()

            if tile_data["special"]:
                tile.set_special()
            else:
                tile.remove_special()

            if tile_data["pawn"] is not None:
                from gameLogic.pawn import Pawn
                pawn = Pawn(tile_data["pawn"], tile)
                tile.set_pawn(pawn)
                player = gm.get_players()[tile_data["pawn"]]
                if pawn not in player.get_pawn_list():
                    player.set_pawn(pawn)


        players_disks = state.get("players_disks", [])

        for i, player in enumerate(gm.get_players()):
            if i >= len(players_disks):
                continue

            disk_list = player.get_disk_list()
            server_disks = players_disks[i]

            if state["phase"] == "PLACEMENT":
                for disk in disk_list:
                    disk.reveal()
                continue

            if not disk_list:
                from gameLogic.disk import Disk
                for disk_data in server_disks:
                    disk = Disk(disk_data["value"])
                    if not disk_data["hidden"]:
                        disk.reveal()
                    player.set_disk(disk)
            else:
                from gameLogic.disk import Disk
                player.clear_disks()

                for disk_data in server_disks:
                    disk = Disk(disk_data["value"])
                    if disk_data["hidden"]:
                        disk.hide()
                    else:
                        disk.reveal()
                    player.set_disk(disk)

        selected = state.get("selected_pawn")
        if selected:
            tile = gm.find_tile_by_coords(selected["q"], selected["r"], selected["s"])
            if tile and tile.is_occupied():
                gm.set_selected_pawn(tile.get_pawn())
                gm.set_selected_tile(tile)
        else:
            gm.set_selected_pawn(None)
            gm.set_selected_tile(None)

        players_eliminated = state.get("players_eliminated", [])

        for i, player in enumerate(gm.get_players()):
            if i < len(players_eliminated) and players_eliminated[i]:
                player.eliminate()

            player.clear_pawns()

        for tile in self.__all_tiles:
            if tile.is_occupied():
                pawn = tile.get_pawn()
                player = gm.get_players()[pawn.get_player()]
                if pawn not in player.get_pawn_list():
                    player.set_pawn(pawn)

    # Dessin principal
    def draw(self, screen):
        """
        Rendu complet de la scène :
        - fond
        - grille hexagonale (board)
        - UI via UIRenderer
        - popup si besoin
        """
        w, h = screen.get_size()
        cfg = self._ui_config

        HEADER_H = cfg.header_h
        FOOTER_H = cfg.footer_h
        LEFT_W = cfg.left_w
        RIGHT_W = cfg.right_w

        grid_rect = pygame.Rect(LEFT_W, HEADER_H, w - LEFT_W - RIGHT_W, h - HEADER_H - FOOTER_H)
        left_rect = pygame.Rect(0, HEADER_H, LEFT_W, h - HEADER_H - FOOTER_H)
        right_rect = pygame.Rect(w - RIGHT_W, HEADER_H, RIGHT_W, h - HEADER_H - FOOTER_H)
        header_rect = pygame.Rect(0, 0, w, HEADER_H)
        footer_rect = pygame.Rect(0, h - FOOTER_H, w, FOOTER_H)

        mouse = pygame.mouse.get_pos()

        if self.__background:
            screen.blit(
                pygame.transform.smoothscale(self.__background, (w, h)),
                (0, 0)
            )
        else:
            screen.fill(cfg.black_color_100)

        if self.__last_grid_rect != grid_rect:
            self.__board_renderer.compute_grid_layout(grid_rect)

        self.__ui.draw_header(screen, header_rect, mouse)
        self.__ui.draw_left_panel(screen, left_rect)

        screen.set_clip(grid_rect)

        if self.__bg_hex_image:
            screen.blit(self.__bg_hex_image, self.__bg_hex_pos)

        self.__board_renderer.draw_hex_edges(screen)

        phase = self.__gameManager.get_phase()
        current_player_id = self.__gameManager.get_current_player().get_id()
        pawn_color = cfg.player_colors[current_player_id]

        for tile in self.__all_tiles:
            q, r, _ = tile.get_qrs()

            is_selectable = (
                    phase == "SELECT_PAWN"
                    and tile.is_occupied()
                    and tile.get_pawn().get_player() == current_player_id
            )

            self.__hex.draw_hexagon(
                screen,
                cfg.get_tile_color(tile),
                self.__board_renderer.px(q, r),
                self.__hex_size,
                opacity=0,
                border_color=pawn_color if is_selectable else None,
                border_width=2 if is_selectable else 0
            )

        # SELECTED TILE
        sel = self.__gameManager.get_selected_tile()
        if sel:
            q, r, _ = sel.get_qrs()
            color = cfg.player_colors[self.__gameManager.get_current_player().get_id()]

            self.__hex.draw_hexagon(
                screen,
                color,
                self.__board_renderer.px(q, r),
                self.__hex_size,
                opacity=180,
                border_color=color,
                border_width=3
            )

        # HOVER TILE
        hovered = self.get_click_tile(mouse)
        if hovered and hovered != sel:
            q, r, _ = hovered.get_qrs()
            col = cfg.white_color_100 if (sel and sel.is_restricted()) else cfg.game_hover_color

            self.__hex.draw_hexagon(
                screen,
                col,
                self.__board_renderer.px(q, r),
                self.__hex_size,
                opacity=60 if col != cfg.white_color_100 else 100
            )

        # HOLES
        for tile in self.__all_tiles:
            if tile.get_hole():
                hole_key = f'H{int(tile.get_hole())}'
                if hole_key in self.__IMAGES:
                    q, r, _ = tile.get_qrs()
                    img = self.__IMAGES[hole_key]
                    screen.blit(img, img.get_rect(center=self.__board_renderer.px(q, r)))

        # PAWNS
        pawn_keys = {0: 'Red', 1: 'Blue', 2: 'Green', 3: 'Yellow'}
        for tile in self.__all_tiles:
            if tile.is_occupied():
                q, r, _ = tile.get_qrs()
                key = pawn_keys.get(tile.get_pawn().get_player(), 'Red')

                if key in self.__IMAGES:
                    img = self.__IMAGES[key]
                    screen.blit(img, img.get_rect(center=self.__board_renderer.px(q, r)))

        # POSSIBLE MOVES
        if phase == "MOVE" and self.__gameManager.get_selected_pawn():
            for tile in self.__gameManager.get_list_possible_move():
                q, r, _ = tile.get_qrs()
                pos = self.__board_renderer.px(q, r)
                color = "yellow" if tile.get_special() else "grey"
                pygame.draw.circle(
                    screen,
                    color,
                    (int(pos[0]), int(pos[1])),
                    self.__hex_size // 3
                )

        screen.set_clip(None)

        self.__ui.draw_right_panel(screen, right_rect)
        self.__ui.draw_footer(screen, footer_rect)

        if self.__show_quit_confirm:
            self.__ui.draw_quit_popup(screen)

        if phase == "GAME_OVER":
            cfg2 = self._director.game_config
            winner = self.__gameManager.get_winner()

            cfg2["winner"] = winner
            cfg2["winner_name"] = self.__player_names[winner.get_id()] if winner else "WINNER"
            cfg2["final_level"] = self.__gameManager.get_current_level()
            cfg2["final_pawn_counts"] = [
                len(p.get_pawn_list()) for p in self.__gameManager.get_players()
            ]
            cfg2["player_list"] = self.__player_names

            self._director.set_start(False)
            self._director.change_scene("victory")
            return