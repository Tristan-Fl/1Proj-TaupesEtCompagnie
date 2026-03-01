import pygame
import random
from .utils import load_background, draw_background_zoomed


class orientation_scene:
    ZOOM_TARGET = 2.5

    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 52)
        self.font_ui = pygame.font.Font(None, 30)
        self.font_btn = pygame.font.Font(None, 36)
        self.bg_image = load_background(self.director.screen)

        self.n_boards = 4
        self.rotations = [0]*self.n_boards

        self.btn_left_rects = []
        self.btn_right_rects = []
        self.play_rect = pygame.Rect(0, 0, 0, 0)
        self.random_rect = pygame.Rect(0, 0, 0, 0)
        self.back_rect = pygame.Rect(10, 10, 90, 34)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                from .mode_menu import mode_menu_scene
                self.director.change_scene(mode_menu_scene)
                return

            for i, rect in enumerate(self.btn_left_rects):
                if rect.collidepoint(event.pos):
                    self.rotations[i] = (self.rotations[i]-1)%6

            for i, rect in enumerate(self.btn_right_rects):
                if rect.collidepoint(event.pos):
                    self.rotations[i] = (self.rotations[i]+1)%6

            if self.random_rect.collidepoint(event.pos):
                self.rotations = [random.randint(0, 5) for _ in range(self.n_boards)]

            if self.play_rect.collidepoint(event.pos):
                self.director.game_config["rotations"] = self.rotations.copy()
                from .loading import loading_scene
                self.director.change_scene(loading_scene)

    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = load_background(screen)
        draw_background_zoomed(screen, self.bg_image, self.director.current_zoom)

        w, h = screen.get_size()
        mouse = pygame.mouse.get_pos()


        pygame.draw.rect(screen, (20, 20, 35), pygame.Rect(0, 0, w, 50))
        col = (255, 255, 255) if self.back_rect.collidepoint(mouse) else (140, 140, 160)
        pygame.draw.rect(screen, (35, 35, 55), self.back_rect, border_radius=6)
        pygame.draw.rect(screen, col, self.back_rect, 2, border_radius=6)
        screen.blit(self.font_ui.render("BACK", True, col),self.font_ui.render("BACK", True, col).get_rect(center=self.back_rect.center))

        title = self.font_title.render("BOARD ORIENTATION", True, (240, 255, 255))
        screen.blit(title, title.get_rect(centerx=w//2,centery=25))

        self.btn_left_rects = []
        self.btn_right_rects = []

        row_h = 60
        start_y = h//2-(self.n_boards*row_h)//2
        btn_w, btn_h = 44, 38
        row_w = 320
        start_x = w//2-row_w//2

        for i in range(self.n_boards):
            y = start_y+i*row_h


            lbl = self.font_ui.render(f"BOARD {i+1}", True, (180, 180, 220))
            screen.blit(lbl, lbl.get_rect(midleft=(start_x, y+btn_h//2)))

            left_rect = pygame.Rect(start_x + 110, y, btn_w, btn_h)
            self.btn_left_rects.append(left_rect)
            lhov = left_rect.collidepoint(mouse)
            pygame.draw.rect(screen, (65, 65, 105) if lhov else (35, 35, 60), left_rect, border_radius=6)
            pygame.draw.rect(screen, (120, 120, 180), left_rect, 1, border_radius=6)
            arr = self.font_btn.render("<", True, (220, 220, 255))
            screen.blit(arr, arr.get_rect(center=left_rect.center))

            val = self.font_ui.render(f"{self.rotations[i]*60}°", True, (255, 210, 80))
            screen.blit(val, val.get_rect(center=(start_x+110+btn_w+44, y+btn_h//2)))

            right_rect = pygame.Rect(start_x+110+btn_w+88, y, btn_w, btn_h)
            self.btn_right_rects.append(right_rect)
            rhov = right_rect.collidepoint(mouse)
            pygame.draw.rect(screen, (65, 65, 105) if rhov else (35, 35, 60), right_rect, border_radius=6)
            pygame.draw.rect(screen, (120, 120, 180), right_rect, 1, border_radius=6)
            arr = self.font_btn.render(">", True, (220, 220, 255))
            screen.blit(arr, arr.get_rect(center=right_rect.center))

        bw, bh = 180, 46
        self.random_rect = pygame.Rect(w//2-bw-12, h-70, bw, bh)
        rhov = self.random_rect.collidepoint(mouse)
        pygame.draw.rect(screen, (50, 50, 85) if rhov else (30, 30, 55), self.random_rect, border_radius=10)
        pygame.draw.rect(screen, (100, 100, 160), self.random_rect, 2, border_radius=10)
        rs = self.font_btn.render("RANDOMIZE", True, (200, 200, 255))
        screen.blit(rs, rs.get_rect(center=self.random_rect.center))

        self.play_rect = pygame.Rect(w//2+12, h-70, bw, bh)
        phov = self.play_rect.collidepoint(mouse)
        pygame.draw.rect(screen, (40, 120, 65) if phov else (25, 85, 45), self.play_rect, border_radius=10)
        pygame.draw.rect(screen, (80, 200, 120), self.play_rect, 2, border_radius=10)
        ps = self.font_btn.render("PLAY", True, (180, 255, 200))
        screen.blit(ps, ps.get_rect(center=self.play_rect.center))
