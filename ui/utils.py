import pygame
import os


class Utils:
    def __init__(self, director):
        self.__director = director
        self.__bg_cache = {}
        self.__BASE_DIR = os.path.dirname(os.path.abspath(__file__))  # /ui
        self.__PROJECT_DIR = os.path.dirname(self.__BASE_DIR)  # /1Proj-TaupesEtCompagnie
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

    def load_background(self, screen, bg_key):
        if bg_key not in self.__bg_cache:
            raw_path = self.__director.ui_config.asset_files[bg_key]
            path = os.path.join(self.__PROJECT_DIR, raw_path)
            self.__bg_cache[bg_key] = pygame.image.load(path).convert()

        return pygame.transform.smoothscale(self.__bg_cache[bg_key], screen.get_size())

    def reload_assets(self):
        self.__bg_cache = {}

    @staticmethod
    def draw_background_zoomed(screen, bg_image, zoom):
        w, h = screen.get_size()
        scaled = pygame.transform.smoothscale_by(bg_image, zoom)
        ox = (w - scaled.get_width()) // 2
        oy = (h - scaled.get_height()) // 2
        screen.blit(scaled, (ox, oy))

    def zoom_in_background(self, screen, bg_key):
        bg = self.load_background(screen, bg_key)
        self.draw_background_zoomed(screen, bg, self.__director.get_zoom())

    @staticmethod
    def scale_contain(surface, max_w, max_h):
        w, h = surface.get_size()
        if w == 0 or h == 0:
            return surface
        ratio = min(max_w / w, max_h / h)
        new_size = (max(1, int(w * ratio)), max(1, int(h * ratio)))
        return pygame.transform.smoothscale(surface, new_size)

    @staticmethod
    def dist2(a, b):
        dx = a[0] - b[0]
        dy = a[1] - b[1]
        return dx * dx + dy * dy

    def display_btn(self, screen, btn_labels, btn_offsets, font_btn, colors=None, btn_start=0, images=None,
                    selected_index=-1):
        cfg = self.__director.ui_config
        w, h = screen.get_size()
        start_y = int(h * cfg.spaceTilte) + btn_start
        btn_rects = []
        mouse_pos = pygame.mouse.get_pos()
        current_hovered = set()

        for i, label in enumerate(btn_labels):
            base_x = cfg.margin_left
            y = start_y + i * (cfg.btn_h + cfg.spacing)

            if label == self.__director.trad.get_ui_word('fullscreen'):
                display_label = self.__director.trad.get_ui_word('windowed') if self.__is_fullscreen else self.__director.trad.get_ui_word('fullscreen')
                text_color = (255, 255, 255)
            else:
                display_label = label
                text_color = colors[i] if (colors and i < len(colors)) else (240, 255, 255)

            text_surf = font_btn.render(display_label, True, text_color)
            btn_w = max(cfg.btn_w, text_surf.get_width() + 40)

            hover_rect = pygame.Rect(base_x, y, btn_w, cfg.btn_h)
            mouse_hovered = hover_rect.collidepoint(mouse_pos)
            kb_selected = (i == selected_index)
            hovered = mouse_hovered or kb_selected

            hover_key = ("btn", i, label)
            if hovered:
                current_hovered.add(hover_key)
                if hover_key not in self.__hovered_menu_buttons:
                    self.__director.audio.play_sfx("hover")
                btn_offsets[i] += (cfg.target_offset - btn_offsets[i]) * cfg.anim_speed
            else:
                btn_offsets[i] += (0 - btn_offsets[i]) * cfg.anim_speed

            x = base_x + btn_offsets[i]
            rect = pygame.Rect(x, y, btn_w, cfg.btn_h)
            btn_rects.append(pygame.Rect(base_x, y, btn_w, cfg.btn_h))

            img_offset = 0
            if images and i in images:
                img_size = cfg.btn_h - 16
                img_scaled = pygame.transform.smoothscale(images[i], (img_size, img_size))
                screen.blit(img_scaled, (x + 12, y + 8))
                img_offset = img_size + 16

            text_surf = font_btn.render(display_label, True, text_color)
            screen.blit(text_surf, text_surf.get_rect(midleft=(x + 20 + img_offset, rect.centery)))

            if hovered:
                hover_color = colors[i] if (colors and i < len(colors)) else (255, 255, 255)
                pygame.draw.rect(screen, hover_color, rect, 2, border_radius=10)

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