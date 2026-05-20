import os
import pygame
from pygame.constants import K_ESCAPE

from ui.scenes.base_scene import BaseScene


class VictoryScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        cfg = self._ui_config

        bg_file = cfg.asset_files.get("BG_game")
        bg_path = self._utils.get_path(bg_file) if bg_file else None
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None

        game_cfg = director.game_config
        self.__winner_name = game_cfg.get("winner_name", "WINNER")
        self.__final_board_shot = game_cfg.get("final_board_shot")
        self.__final_level = game_cfg.get("final_level", 1)
        self.__final_pawn_counts = game_cfg.get("final_pawn_counts", [])
        self.__player_names = game_cfg.get(
            "player_list",
            [f"PLAYER {i + 1}" for i in range(len(self.__final_pawn_counts))]
        )

        self.__title_font = cfg.font_title
        self.__winner_font = pygame.font.Font(None, 54)
        self.__section_font = cfg.font_popup
        self.__stat_font = cfg.font_ui
        self.__button_font = cfg.font_btn

        self.__main_menu_rect = pygame.Rect(0, 0, cfg.btn_w, cfg.btn_h)
        self.__back_offset = 0
        self.__back_surf = self.__button_font.render("MAIN MENU", True, (255, 255, 255))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.__main_menu_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                self._director.audio.play_sfx("click")
                self._director.change_scene("main")

    def update(self):
        pass

    def draw_panel_box(self, screen, rect):
        cfg = self._ui_config
        panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        pygame.draw.rect(panel, cfg.game_panel_bg, panel.get_rect(), border_radius=16)
        pygame.draw.rect(panel, cfg.game_panel_border, panel.get_rect(), 2, border_radius=16)
        screen.blit(panel, rect.topleft)

    def draw_left_panel(self, screen, rect):
        cfg = self._ui_config

        title = self.__title_font.render("VICTORY", True, cfg.error)
        subtitle = self.__winner_font.render(f"{self.__winner_name} WINS!", True, (245, 245, 245))
        label = self.__section_font.render("Final board", True, (230, 235, 245))

        screen.blit(title, (rect.x, rect.y))
        screen.blit(subtitle, (rect.x, rect.y + 95))
        pygame.draw.line(screen, cfg.error, (rect.x, rect.y + 170), (rect.x + 230, rect.y + 170), 4)
        screen.blit(label, (rect.x, rect.y + 188))

        x = rect.x
        y = rect.y + 250

        stats_title = self.__section_font.render("Stats", True, (245, 248, 255))
        screen.blit(stats_title, (x, y))
        y += 44

        txt = self.__stat_font.render(f"Board reached : {self.__final_level}", True, (220, 230, 245))
        screen.blit(txt, (x, y))
        y += 34

        txt = self.__stat_font.render("Pawns remaining :", True, (245, 248, 255))
        screen.blit(txt, (x, y))
        y += 34

        for i, count in enumerate(self.__final_pawn_counts):
            player_name = self.__player_names[i] if i < len(self.__player_names) else f"PLAYER {i + 1}"
            color = self._ui_config.player_colors[i % len(self._ui_config.player_colors)]
            txt = self.__stat_font.render(f"{player_name} : {count}", True, color)
            screen.blit(txt, (x, y))
            y += 30

    def draw_board_panel(self, screen, rect):
        self.draw_panel_box(screen, rect)

        if self.__final_board_shot is None:
            txt = self.__section_font.render("No final board available", True, (230, 235, 245))
            screen.blit(txt, txt.get_rect(center=rect.center))
            return

        img = self.__final_board_shot.convert_alpha()
        iw, ih = img.get_size()
        rw, rh = rect.width - 24, rect.height - 24

        scale = min(rw / iw, rh / ih)
        new_size = (max(1, int(iw * scale)), max(1, int(ih * scale)))
        scaled = pygame.transform.smoothscale(img, new_size)

        img_rect = scaled.get_rect(center=rect.center)
        screen.blit(scaled, img_rect)

    def draw(self, screen):
        cfg = self._ui_config
        w, h = screen.get_size()

        if self.__background:
            screen.blit(pygame.transform.smoothscale(self.__background, (w, h)), (0, 0))
        else:
            screen.fill(cfg.game_bg)

        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 35))
        screen.blit(overlay, (0, 0))

        left_rect = pygame.Rect(int(w * 0.05), int(h * 0.08), int(w * 0.26), int(h * 0.80))
        board_rect = pygame.Rect(int(w * 0.37), int(h * 0.08), int(w * 0.58), int(h * 0.78))

        self.draw_left_panel(screen, left_rect)
        self.draw_board_panel(screen, board_rect)

        self.__main_menu_rect, _, self.__back_offset = self._utils.display_btn_back(
            screen,
            self.__back_offset,
            self.__back_surf
        )