import os
import pygame

from ui.scenes.base_scene import BaseScene


class VictoryScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        cfg = self._ui_config

        bg_file = cfg.asset_files.get("BG_game")
        bg_path = self._utils.get_path(bg_file) if bg_file else None
        self.__background = pygame.image.load(bg_path).convert() if os.path.isfile(bg_path) else None

        if cfg.current_theme == "DEFAULT":
            png_file = cfg.asset_files.get("win_classic")
        else:
            png_file = cfg.asset_files.get("win_spy")

        png_path = self._utils.get_path(png_file) if png_file else None
        self.__victory_png = pygame.image.load(png_path).convert_alpha() if os.path.isfile(png_path) else None

        game_cfg = director.game_config
        self.__winner_name = game_cfg.get("winner_name", "WINNER")

        self.__title_font = cfg.font_title
        self.__winner_font = pygame.font.Font(None, 54)
        self.__section_font = cfg.font_popup
        self.__button_font = cfg.font_btn

        self.__main_menu_rect = pygame.Rect(0, 0, cfg.btn_w, cfg.btn_h)
        self.__back_offset = 0
        self.__back_surf = self.__button_font.render(self._director.trad.get_ui_word("main_menu"), True, cfg.white_color_100)

        self._director.audio.play_sfx("win")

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

        title = self.__title_font.render(self._director.trad.get_ui_word('victory'), True, cfg.error)
        subtitle = self.__winner_font.render(f"{self.__winner_name} {self._director.trad.get_ui_word('wins')}!", True, cfg.win_color_100)

        screen.blit(title, (rect.x, rect.y))
        screen.blit(subtitle, (rect.x, rect.y + 95))
        pygame.draw.line(screen, cfg.error, (rect.x, rect.y + 170), (rect.x + 230, rect.y + 170), 4)

    def draw_image_panel(self, screen, rect):
        self.draw_panel_box(screen, rect)

        img = self.__victory_png
        iw, ih = img.get_size()
        rw, rh = rect.width - 24, rect.height - 24

        scale = min(rw/iw, rh/ih)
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
        image_rect = pygame.Rect(int(w * 0.46), int(h * 0.14), int(w * 0.42), int(h * 0.60))

        self.draw_left_panel(screen, left_rect)
        self.draw_image_panel(screen, image_rect)

        self.__main_menu_rect, _, self.__back_offset = self._utils.display_btn_back(screen,self.__back_offset,self.__back_surf)