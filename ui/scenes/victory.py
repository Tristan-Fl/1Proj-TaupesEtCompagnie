import pygame
from ui.scenes.base_scene import BaseScene
from ui.hex_render import HexRenderer


class VictoryScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)
        self._ZOOM_TARGET = self._ui_config.victory_zoom
        self.__font_sub = pygame.font.Font(None, 52)

        # Données du gagnant
        self.__winner = director.game_config.get("winner", None)
        self.__winner_id = self.__winner.get_id() if self.__winner else 0
        self.__winner_name = f"PLAYER {self.__winner_id + 1}"
        self.__winner_color = self._ui_config.player_colors[self.__winner_id % len(self._ui_config.player_colors)]

        # État final du plateau
        self.__final_tiles = director.game_config.get("final_tiles")
        self.__final_rotations = director.game_config.get("final_rotations")
        self.__final_board = director.game_config.get("final_board", 0)

        # Rendu hex partagé (plus de duplication avec GameScene)
        self.__hex = HexRenderer()
        self.__hex_size = 35
        self.__offset_x = 0
        self.__offset_y = 0
        self.__layout_computed = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._back_rect.collidepoint(event.pos):
                self._director.change_scene("main")

    def __draw_final_board(self, screen, board_rect):
        if not self.__final_tiles:
            return

        # Calcul layout une seule fois
        if not self.__layout_computed:
            self.__hex_size, self.__offset_x, self.__offset_y = self.__hex.compute_layout(self.__final_tiles, board_rect)
            self.__layout_computed = True

        pygame.draw.rect(screen, (20, 20, 35), board_rect, border_radius=12)
        pygame.draw.rect(screen, (60, 60, 90), board_rect, 2, border_radius=12)
        screen.set_clip(board_rect)

        colors = self._ui_config.player_colors
        for tile in self.__final_tiles:
            q, r, _ = tile.get_qrs()
            pos = self.__hex.hex_to_pixel(
                q, r, self.__hex_size, self.__offset_x, self.__offset_y,
                self.__final_rotations, self.__final_board)
            pawn = tile.get_pawn()
            if pawn is not None:
                color = colors[pawn.get_player() % len(colors)]
                border = color
            else:
                color  = (45, 45, 65)
                border = (80, 80, 110)
            HexRenderer.draw_hexagon(screen, color, pos, self.__hex_size, opacity=180, border_color=border, border_width=2)

        screen.set_clip(None)

    def draw(self, screen):
        self._utils.zoom_in_background(screen)
        w, h = screen.get_size()
        cfg = self._ui_config
        cfg.w, cfg.h = w, h

        # Titre coloré avec la couleur du gagnant
        self._utils.display_title(screen, "VICTORY", color=self.__winner_color)

        # Sous-titre
        sub_surf = self.__font_sub.render(f"{self.__winner_name} WINS!", True, (240, 255, 255))
        screen.blit(sub_surf, (cfg.margin_left, int(h * 0.08) + 95))

        # Ligne décorative
        pygame.draw.rect(screen, self.__winner_color, pygame.Rect(cfg.margin_left, int(h * 0.08) + 155, 200, 4), border_radius=2)

        # Plateau final (moitié droite de l'écran)
        board_rect = pygame.Rect(w // 2, int(h * 0.08), w // 2 - 20, h - int(h * 0.08) - 20)
        self.__draw_final_board(screen, board_rect)

        # Bouton MAIN MENU
        menu_surf = self._font_btn.render("MAIN MENU", True, (240, 255, 255))
        self._back_rect, _ = self._utils.display_btn_back(screen, self._back_offset, menu_surf)