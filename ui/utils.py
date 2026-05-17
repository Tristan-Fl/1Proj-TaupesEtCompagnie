import pygame
import os



class Utils:
    def __init__(self, director):
        self.__director = director
        self.__bg_original = None
        self.__BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # /ui
        self.__PROJECT_DIR = os.path.dirname(self.__BASE_DIR) #/1Proj-TaupesEtCompagnie
        self.__is_fullscreen = getattr(self.__director, 'fullscreen', False)

        # états séparés pour le hover
        self.__hovered_menu_buttons = set()
        self.__back_hovered = False

    def get_path(self, filename):
        return os.path.join(self.__PROJECT_DIR, filename)

    def display_title(self, screen, text, color=None):
        cfg = self.__director.ui_config
        w, h = screen.get_size()
        if color is None:
            color = (240, 255, 255)
        title_surf = cfg.font_title.render(text, True, color)
        screen.blit(title_surf, (cfg.margin_left, int(h * 0.08)))

    def load_background(self, screen):
        if self.__bg_original is None:
            raw_path = self.__director.ui_config.asset_files['BG_menu']
            path = os.path.join(self.__PROJECT_DIR, raw_path)
            self.__bg_original = pygame.image.load(path).convert()
        return pygame.transform.smoothscale(self.__bg_original, screen.get_size())

    def reload_assets(self):
        self.__bg_original = None

    def draw_background_zoomed(self, screen, bg_image, zoom):
        w, h = screen.get_size()
        scaled = pygame.transform.smoothscale_by(bg_image, zoom)
        ox = (w - scaled.get_width())  // 2
        oy = (h - scaled.get_height()) // 2
        screen.blit(scaled, (ox, oy))

    def zoom_in_background(self, screen):
        if self.__bg_original is None or self.__bg_original.get_size() != screen.get_size():
            self.__bg_original = self.load_background(screen)
        self.draw_background_zoomed(screen, self.__bg_original,
                                    self.__director.get_zoom())

    def scale_contain(self, surface, max_w, max_h):
        w, h = surface.get_size()
        if w == 0 or h == 0:
            return surface
        ratio = min(max_w / w, max_h / h)
        new_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
        return pygame.transform.smoothscale(surface, new_size)

    def dist2(self, a, b):
        dx = a[0] - b[0]
        dy = a[1] - b[1]
        return dx * dx + dy * dy

    def display_btn(self, screen, btn_labels, btn_offsets, font_btn, colors=None):
        cfg = self.__director.ui_config
        w, h = screen.get_size()
        start_y = int(h * cfg.spaceTilte)
        btn_rects = []
        mouse_pos = pygame.mouse.get_pos()

        current_hovered = set()

        for i, label in enumerate(btn_labels):
            base_x = cfg.margin_left
            y = start_y + i * (cfg.btn_h + cfg.spacing)

            if label == "FULLSCREEN":
                fs_state = "ON" if self.__is_fullscreen else "OFF"
                display_label = f"FULLSCREEN : {fs_state}"
                text_color = (100, 255, 100) if self.__is_fullscreen else (255, 100, 100)
            else:
                display_label = label
                text_color = colors[i] if (colors and i < len(colors)) else (240, 255, 255)

            text_surf = font_btn.render(display_label, True, text_color)
            btn_w = max(cfg.btn_w, text_surf.get_width() + 40)

            hover_rect = pygame.Rect(base_x, y, btn_w, cfg.btn_h)
            hovered = hover_rect.collidepoint(mouse_pos)

            hover_key = ("btn", i, label)
            if hovered:
                current_hovered.add(hover_key)
                if hover_key not in self.__hovered_menu_buttons:
                    self.__director.audio.play_sfx("hover")
                btn_offsets[i] += (cfg.target_offset - btn_offsets[i]) * cfg.anim_speed
            else:
                btn_offsets[i] += (0 - btn_offsets[i]) * cfg.anim_speed

            x = base_x + btn_offsets[i]
            rect = pygame.Rect(x, y, cfg.btn_w, cfg.btn_h)
            btn_rects.append(pygame.Rect(base_x, y, cfg.btn_w, cfg.btn_h))

            text_surf = font_btn.render(display_label, True, text_color)
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20, rect.centery)))

            if hovered:
                pygame.draw.rect(screen, (255, 255, 255), rect, 2, border_radius=10)

        self.__hovered_menu_buttons = current_hovered
        return mouse_pos, btn_rects

    def display_btn_back(self, screen, exit_offset, exit_surf):
        cfg = self.__director.ui_config
        w, h = screen.get_size()
        exit_y = h - cfg.btn_h - 30
        mouse_pos = pygame.mouse.get_pos()

        hovered = pygame.Rect(cfg.margin_left + exit_offset, exit_y,
                              cfg.btn_w, cfg.btn_h).collidepoint(mouse_pos)

        if hovered and not self.__back_hovered:
            self.__director.audio.play_sfx("hover")

        self.__back_hovered = hovered

        if hovered:
            exit_offset += (cfg.target_offset - exit_offset) * cfg.anim_speed
        else:
            exit_offset += (0 - exit_offset) * cfg.anim_speed

        exit_x = cfg.margin_left + exit_offset
        exit_rect = pygame.Rect(cfg.margin_left, exit_y, cfg.btn_w, cfg.btn_h)

        screen.blit(exit_surf,
                    exit_surf.get_rect(midleft=(exit_x + 20, exit_y + cfg.btn_h // 2)))

        if hovered:
            pygame.draw.rect(screen, (255, 255, 255),
                             pygame.Rect(exit_x, exit_y, cfg.btn_w, cfg.btn_h),
                             2, border_radius=10)

        return exit_rect, mouse_pos, exit_offset

    def toggle_fullscreen(self):
        self.__is_fullscreen = not self.__is_fullscreen
        self.__director.fullscreen = self.__is_fullscreen
        if self.__is_fullscreen:
            self.__director.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.__director.screen = pygame.display.set_mode((1200, 700))
        self.__bg_original = None