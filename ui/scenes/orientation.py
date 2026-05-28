import random
import os
import pygame
from ui.scenes.base_scene import BaseScene
from ui.scenes.network import NetworkScene

class OrientationScene(BaseScene):
    def __init__(self, director):
        super().__init__(director)

        cfg_ui_config = self._director.ui_config
        cfg = director.game_config

        self.__network = NetworkScene(director)

        self.__font_val = pygame.font.Font(None, 36)
        self.__font_label = pygame.font.Font(None, 30)

        self.__n_boards = cfg.get("boards")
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
            if self.__n_boards > 4:
                if i > 4:
                    y = random.randrange(1,4)
                    path = self._director.ui_config.asset_files[f'B{y}']
                else :
                    path = self._director.ui_config.asset_files[f'B{i}']

            else :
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

        # Met à jour le nombre de plateaux si la config a changé
        current_n_boards = self._director.game_config.get("boards")
        if current_n_boards != self.__n_boards:
            self.__n_boards = current_n_boards
            self.__rotations = [0] * self.__n_boards
            self.__board_images = self.load_board_images()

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
        buttons_h = len(self.__btn_labels) * (cfg.btn_h + cfg.spacing)
        boards_top = int(h * cfg.spaceTilte) + buttons_h + cfg.spacing * 2
        back_y = h - cfg.btn_h - 30
        available_h = back_y - boards_top - cfg.spacing

        if self.__n_boards >= 5:
            cols, rows = 3, 2
            grid_w = int(w * 0.70)
            grid_x = int(w * 0.25)
            row_gap = 100
        else:
            cols, rows = self.__n_boards, 1
            grid_w = w - cfg.margin_left - 20
            grid_x = cfg.margin_left
            row_gap = 0

        cell_w = grid_w // cols
        cell_h = available_h // rows

        self.__btn_left_rects = []
        self.__btn_right_rects = []

        for i in range(self.__n_boards):
            row = i // cols
            col = i % cols

            cx = int(grid_x + col * cell_w + cell_w // 2)
            block_y_offset = -60
            cy = int(boards_top + row * cell_h + cell_h // 2 + row * row_gap + block_y_offset)

            arrow_w = 44
            # Ajuste la taille et le placement pour le mode sur 2 lignes
            if rows == 2:
                hex_size = max(min(cell_w // 2 - 26, cell_h // 2 - 22), 10)
                preview_size = int(hex_size * 1.80)

                preview_y = cy - 30
                label_y = preview_y + preview_size + 6
                value_y = label_y + 34

                left_rect = pygame.Rect(int(cx - preview_size - arrow_w + 8), int(preview_y - 18), arrow_w, 40)
                right_rect = pygame.Rect(int(cx + preview_size - 8), int(preview_y - 18), arrow_w, 40)
            else:
                hex_size = max(min(cell_w // 2 - arrow_w - 16, cell_h // 2 - 45), 10)
                preview_size = hex_size

                preview_y = cy - 20
                label_y = cy + hex_size - 10
                value_y = cy + hex_size + 14

                left_rect = pygame.Rect(int(cx - hex_size - arrow_w), int(cy - 40), arrow_w, 40)
                right_rect = pygame.Rect(int(cx + hex_size), int(cy - 40), arrow_w, 40)
            # Dessin du plateau
            self.draw_board_preview(screen, cx, preview_y, preview_size, self.__rotations[i], i)

            # Texte du nom du plateau
            lbl = self.__font_label.render(
                f"{self._director.trad.get_ui_word('board')} {i + 1}",
                True,
                cfg.white_color_100
            )
            screen.blit(lbl, lbl.get_rect(centerx=cx, top=int(label_y)))

            # Texte de la rotation
            val = self.__font_val.render(
                f"{self.__rotations[i] * 60}°",
                True,
                cfg.white_color_100
            )
            screen.blit(val, val.get_rect(centerx=cx, top=int(value_y)))

            self.__btn_left_rects.append(left_rect)
            self.__btn_right_rects.append(right_rect)

            # Flèche gauche
            if left_rect.collidepoint(mouse):
                pygame.draw.rect(screen, cfg.white_color_100, left_rect, 2, border_radius=6)
            arrow_left = self._ui_config.font_btn.render("<", True, cfg.white_color_100)
            screen.blit(arrow_left, arrow_left.get_rect(center=left_rect.center))

            # Flèche droite
            if right_rect.collidepoint(mouse):
                pygame.draw.rect(screen, cfg.white_color_100, right_rect, 2, border_radius=6)
            arrow_right = self._ui_config.font_btn.render(">", True, cfg.white_color_100)
            screen.blit(arrow_right, arrow_right.get_rect(center=right_rect.center))