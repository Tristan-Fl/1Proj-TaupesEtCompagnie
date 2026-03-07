import pygame
import random
from .utils import load_background, draw_background_zoomed
from .variable_ui import VarUi


class orientation_scene:
    ZOOM_TARGET = 2.5

    # Initialise la scene, les boutons, etc
    def __init__(self, director):
        self.director = director
        self._font_title = pygame.font.Font(None, 90)
        self._font_btn = pygame.font.Font(None, 42)
        self._font_val = pygame.font.Font(None, 36)
        self._bg_image = load_background(self.director.screen)

        self.n_boards = 4
        self.rotations = [0] * self.n_boards

        self._back_offset = 0.0
        self._random_offset = 0.0
        self._play_offset = 0.0

        self._back_rect = pygame.Rect(0, 0, 0, 0)
        self._random_rect = pygame.Rect(0, 0, 0, 0)
        self._play_rect = pygame.Rect(0, 0, 0, 0)
        self._btn_left_rects = []
        self._btn_right_rects = []

    # Gere les clics
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self._back_rect.collidepoint(event.pos):
                from .mode_menu import mode_menu_scene
                self.director.change_scene(mode_menu_scene)
                return

            for i, rect in enumerate(self._btn_left_rects):
                if rect.collidepoint(event.pos):
                    self.rotations[i] = (self.rotations[i] - 1) % 6

            for i, rect in enumerate(self._btn_right_rects):
                if rect.collidepoint(event.pos):
                    self.rotations[i] = (self.rotations[i] + 1) % 6

            if self._random_rect.collidepoint(event.pos):
                self.rotations = [random.randint(0, 5) for _ in range(self.n_boards)]

            if self._play_rect.collidepoint(event.pos):
                self.director.game_config["rotations"] = self.rotations.copy()
                from .loading import loading_scene
                self.director.change_scene(loading_scene)

    def update(self):
        pass

    # Dessine toute la scene
    def draw(self, screen):
        if self._bg_image.get_size() != screen.get_size():
            self._bg_image = load_background(screen)
        draw_background_zoomed(screen, self._bg_image, self.director.current_zoom)

        w, h = screen.get_size()
        mouse = pygame.mouse.get_pos()

        anim_speed = 0.18
        target_offset = 20
        margin_left = 60
        btn_w, btn_h = 320, 60
        spacing = 18
        arrow_w = 44

        title_surf = self._font_title.render("ORIENTATION", True, (240, 255, 255))
        screen.blit(title_surf, (margin_left, int(h * 0.08)))

        start_y = int(h * VarUi.spaceTilte)

        play_y = start_y
        rand_y = play_y + btn_h + spacing
        boards_start_y = rand_y + btn_h + spacing
        back_y = h - btn_h - 30

        # Bouton play
        self._play_rect = pygame.Rect(margin_left, play_y, btn_w, btn_h)
        play_hov = pygame.Rect(
            margin_left + self._play_offset, play_y, btn_w, btn_h
        ).collidepoint(mouse)

        if play_hov:
            self._play_offset += (target_offset - self._play_offset) * anim_speed
        else:
            self._play_offset += (0 - self._play_offset) * anim_speed

        play_x = margin_left + self._play_offset
        play_surf = self._font_btn.render("PLAY", True, (240, 255, 255))
        screen.blit(play_surf, play_surf.get_rect(midleft=(play_x + 20, play_y + btn_h // 2)))

        if play_hov:
            pygame.draw.rect(
                screen,
                (255, 255, 255),
                pygame.Rect(play_x, play_y, btn_w, btn_h),
                2,
                border_radius=10
            )

        # Bouton randomize avec animation : offset qui augmente quand hover, revient à 0 sinon
        self._random_rect = pygame.Rect(margin_left, rand_y, btn_w, btn_h)
        rand_hov = pygame.Rect(
            margin_left + self._random_offset, rand_y, btn_w, btn_h
        ).collidepoint(mouse)

        if rand_hov:
            self._random_offset += (target_offset - self._random_offset) * anim_speed
        else:
            self._random_offset += (0 - self._random_offset) * anim_speed

        rand_x = margin_left + self._random_offset
        rand_surf = self._font_btn.render("RANDOMIZE", True, (240, 255, 255))
        screen.blit(rand_surf, rand_surf.get_rect(midleft=(rand_x + 20, rand_y + btn_h // 2)))

        if rand_hov:
            pygame.draw.rect(
                screen,
                (255, 255, 255),
                pygame.Rect(rand_x, rand_y, btn_w, btn_h),
                2,
                border_radius=10
            )

        # Lignes des boards + fleches
        total_h = 2 * (btn_h + spacing) + self.n_boards * (btn_h + spacing) + (btn_h + spacing) - spacing
        start_y = (h - total_h) // 2

        self._btn_left_rects = []
        self._btn_right_rects = []

        for i in range(self.n_boards):
            y = boards_start_y + i * (btn_h + spacing)

            # Label "BOARD 1,2,3,4"
            lbl = self._font_btn.render(f"BOARD {i+1}", True, (240, 255, 255))
            screen.blit(lbl, lbl.get_rect(midleft=(margin_left + 20, y + btn_h // 2)))

            # Fleche gauche
            left_rect = pygame.Rect(margin_left + 190, y + 10, arrow_w, btn_h - 20)
            self._btn_left_rects.append(left_rect)
            if left_rect.collidepoint(mouse):
                pygame.draw.rect(screen, (255, 255, 255), left_rect, 2, border_radius=6)

            arr_l = self._font_btn.render("<", True, (240, 255, 255))
            screen.blit(arr_l, arr_l.get_rect(center=left_rect.center))

            # Valeur en degres
            val = self._font_val.render(f"{self.rotations[i] * 60}°", True, (255, 210, 80))
            screen.blit(val, val.get_rect(center=(margin_left + 190 + arrow_w + 30, y + btn_h // 2)))

            # Fleche droite
            right_rect = pygame.Rect(margin_left + 190 + arrow_w + 60, y + 10, arrow_w, btn_h - 20)
            self._btn_right_rects.append(right_rect)
            if right_rect.collidepoint(mouse):
                pygame.draw.rect(screen, (255, 255, 255), right_rect, 2, border_radius=6)

            arr_r = self._font_btn.render(">", True, (240, 255, 255))
            screen.blit(arr_r, arr_r.get_rect(center=right_rect.center))

        # Bouton back
        self._back_rect = pygame.Rect(margin_left, back_y, btn_w, btn_h)
        back_hov = pygame.Rect(
            margin_left + self._back_offset, back_y, btn_w, btn_h
        ).collidepoint(mouse)

        if back_hov:
            self._back_offset += (target_offset - self._back_offset) * anim_speed
        else:
            self._back_offset += (0 - self._back_offset) * anim_speed

        back_x = margin_left + self._back_offset
        back_surf = self._font_btn.render("BACK", True, (240, 255, 255))
        screen.blit(back_surf, back_surf.get_rect(midleft=(back_x + 20, back_y + btn_h // 2)))

        if back_hov:
            pygame.draw.rect(
                screen,
                (255, 255, 255),
                pygame.Rect(back_x, back_y, btn_w, btn_h),
                2,
                border_radius=10
            )
