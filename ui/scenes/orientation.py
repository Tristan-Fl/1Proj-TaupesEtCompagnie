import random
import os
import pygame
from ui.scenes.base_scene import BaseScene
from ui.scenes.network import NetworkScene

class OrientationScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        cfg_ui_config = self._director.ui_config

        self.__network = NetworkScene(director)

        self.__font_val = pygame.font.Font(None, 36)
        self.__font_label = pygame.font.Font(None, 30)

        self.__n_boards = 4
        self.__rotations = [0] * self.__n_boards

        self.__btn_labels = [self._director.trad.get_ui_word('play'), self._director.trad.get_ui_word('randomize')]
        self.__btn_offsets = [0.0] * len(self.__btn_labels)
        self.__btn_rects = []

        self.__btn_left_rects = []
        self.__btn_right_rects = []
        self.__play_rect = pygame.Rect(cfg_ui_config.black_color_0)
        self.__random_rect = pygame.Rect(cfg_ui_config.black_color_0)

        self.__board_images = self.load_board_images()

    def load_board_images(self):
        images = []
        for i in range(1, self.__n_boards + 1):
            path = self._director.ui_config.asset_files[f'B{i}']
            if os.path.isfile(path):
                images.append(pygame.image.load(path).convert_alpha())
            else:
                images.append(None)
        return images

    def activate(self, i):
        self._director.audio.play_sfx("click")
        if i == 0:
            self._director.game_config["rotations"] = self.__rotations.copy()
            if not self._director.get_host():
                self._director.change_scene("loading")
            else:
                self._director.change_scene("network")
        elif i == 1:
            self.__rotations = [random.randint(0, 5) for _ in range(self.__n_boards)]

    def draw_board_preview(self, screen, cx, cy, size, rotation_steps, board_index):
        img = self.__board_images[board_index]
        if img is None:
            return
        angle_deg = rotation_steps * 60
        iw, ih = img.get_size()
        ratio = iw / ih
        if ratio >= 1:
            scaled = pygame.transform.smoothscale(img, (size * 2, int(size * 2 / ratio)))
        else:
            scaled = pygame.transform.smoothscale(img, (int(size * 2 * ratio), size * 2))
        rotated = pygame.transform.rotate(scaled, -angle_deg)
        screen.blit(rotated, rotated.get_rect(center=(int(cx), int(cy))))

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._back_rect.collidepoint(event.pos):
                self._director.audio.play_sfx("click")
                self._director.change_scene("players")
                return
            for i, rect in enumerate(self.__btn_left_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__rotations[i] = (self.__rotations[i] - 1) % 6
            for i, rect in enumerate(self.__btn_right_rects):
                if rect.collidepoint(event.pos):
                    self._director.audio.play_sfx("click")
                    self.__rotations[i] = (self.__rotations[i] + 1) % 6
            if self.__random_rect.collidepoint(event.pos):
                self.activate(1)
            if self.__play_rect.collidepoint(event.pos):
                self.activate(0)

        if self.nav_key(event, len(self.__btn_labels)):
            self.activate(self._selected_index)

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._director.audio.play_sfx("click")
            self._director.change_scene("players")
            return

    def draw(self, screen):
        self._utils.zoom_in_background(screen, "BG_menu")
        cfg = self._ui_config
        w, h = screen.get_size()
        mouse = pygame.mouse.get_pos()
        arrow_w = 44

        self._utils.display_title(screen, self._director.trad.get_ui_word('orientation'))

        # Boutons PLAY et RANDOMIZE
        _, self.__btn_rects = self._utils.display_btn(screen, self.__btn_labels, self.__btn_offsets, self._ui_config.font_btn, selected_index=self._selected_index)

        # Récupère les rects PLAY et RANDOMIZE depuis btn_rects
        if len(self.__btn_rects) >= 2:
            self.__play_rect   = self.__btn_rects[0]
            self.__random_rect = self.__btn_rects[1]

        # Bouton BACK
        self.draw_back_btn(screen)

        # Zone des plateaux : commence sous les boutons
        start_y = int(h * cfg.spaceTilte)
        buttons_h = len(self.__btn_labels) * (cfg.btn_h + cfg.spacing)
        boards_top = start_y + buttons_h + cfg.spacing * 2
        back_y = h - cfg.btn_h - 30
        available_w = w - cfg.margin_left - 20
        cell_w = available_w // self.__n_boards
        available_h = back_y - boards_top - cfg.spacing
        hex_size = max(min(cell_w // 2 - arrow_w - 16, available_h // 2 - 40), 10)

        self.__btn_left_rects  = []
        self.__btn_right_rects = []

        for i in range(self.__n_boards):
            cx = cfg.margin_left + i * cell_w + cell_w // 2
            cy = boards_top + available_h // 2

            self.draw_board_preview(screen, cx, cy - 20, hex_size, self.__rotations[i], i)

            lbl = self.__font_label.render(f"{self._director.trad.get_ui_word('board')} {i + 1}", True, cfg.white_color_100)
            screen.blit(lbl, lbl.get_rect(centerx=cx, top=cy + hex_size - 10))

            val = self.__font_val.render(f"{self.__rotations[i] * 60}°", True, cfg.white_color_100)
            screen.blit(val, val.get_rect(centerx=cx, top=cy + hex_size + 14))

            left_rect  = pygame.Rect(cx - hex_size - arrow_w, cy - 40, arrow_w, 40)
            right_rect = pygame.Rect(cx + hex_size, cy - 40, arrow_w, 40)
            self.__btn_left_rects.append(left_rect)
            self.__btn_right_rects.append(right_rect)

            if left_rect.collidepoint(mouse):
                pygame.draw.rect(screen, cfg.white_color_100, left_rect, 2, border_radius=6)
            arrow = self._ui_config.font_btn.render("<", True, cfg.white_color_100)
            screen.blit(arrow, arrow.get_rect(center=left_rect.center))

            if right_rect.collidepoint(mouse):
                pygame.draw.rect(screen, cfg.white_color_100, right_rect, 2, border_radius=6)
            arrow = self._ui_config.font_btn.render(">", True, cfg.white_color_100)
            screen.blit(arrow, arrow.get_rect(center=right_rect.center))