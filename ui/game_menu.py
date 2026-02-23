import pygame
from .utils import load_background


class game_scene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 36)
        self.font_ui = pygame.font.Font(None, 28)
        self.font_big = pygame.font.Font(None, 90)
        self.bg_image = load_background(self.director.screen)

        config = self.director.game_config
        self.n_players = config.get("players", 2)

        self.player_colors = [(220,70,70), (70,120,220), (70,200,70), (220,190,60)]
        self.player_names = [f"PLAYER {i+1}" for i in range(self.n_players)]
        self.current_player = 0

        self.back_rect = pygame.Rect(10, 8, 90, 34)


    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                from .menu import main_menu_scene
                self.director.change_scene(main_menu_scene)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.current_player = (self.current_player + 1) % self.n_players


    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = load_background(screen)

        w, h = screen.get_size()

        HEADER_H = 50
        GRID_W = int(w*0.78)
        PANEL_W = w-GRID_W
        DARK = (20,20,35)
        MID = (35,35,55)

        header_rect = pygame.Rect(0,0,w,HEADER_H)
        grid_rect   = pygame.Rect(0,HEADER_H,GRID_W,h-HEADER_H)
        panel_rect  = pygame.Rect(GRID_W,HEADER_H,PANEL_W,h-HEADER_H)

        mouse = pygame.mouse.get_pos()
        screen.blit(self.bg_image, (0, 0))

        pygame.draw.rect(screen, DARK, header_rect)

        col = (255,255,255) if self.back_rect.collidepoint(mouse) else (140, 140, 160)
        pygame.draw.rect(screen, MID, self.back_rect, border_radius=6)
        pygame.draw.rect(screen, col, self.back_rect, 2, border_radius=6)
        quit_surf = self.font_ui.render("QUIT", True, col)
        screen.blit(quit_surf, quit_surf.get_rect(center=self.back_rect.center))

        title_surf = self.font_title.render("TAUPES ET COMPAGNIES", True, (240, 255, 255))
        screen.blit(title_surf, title_surf.get_rect(center=(w // 2, HEADER_H // 2)))

        pygame.draw.rect(screen, DARK, grid_rect)

        size   = min(grid_rect.w, grid_rect.h) - 60
        square = pygame.Rect(0, 0, size, size)
        square.center = grid_rect.center

        pygame.draw.rect(screen, MID, square, border_radius=16)
        pygame.draw.rect(screen, (70, 70, 130), square, 2, border_radius=16)

        ph = self.font_big.render("placeholder grid", True, (50, 50, 80))
        screen.blit(ph, ph.get_rect(center=square.center))



        pygame.draw.rect(screen, (15, 15, 28), panel_rect)
        pygame.draw.rect(screen, (40, 40, 65), panel_rect, 1)

        px = GRID_W + 12
        py = HEADER_H + 16
        bw = PANEL_W - 24

        for i in range(self.n_players):
            active = (i == self.current_player)
            box    = pygame.Rect(px, py, bw, 60)

            pygame.draw.rect(screen, (45, 32, 65) if active else (25, 25, 45), box, border_radius=8)
            pygame.draw.rect(screen, self.player_colors[i], box, 2, border_radius=8)
            pygame.draw.circle(screen, self.player_colors[i], (px + 16, box.centery), 6)

            screen.blit(
                self.font_ui.render(self.player_names[i], True, (255,255,255)),
                (px + 30, box.top + 8)
            )
            if active:
                screen.blit(
                    self.font_ui.render("your turn", True, (255, 210, 50)),
                    (px + 30, box.top + 32)
                )
            py += 68
        py += 12

        self._box(screen, px, py, bw, 85, "placeholder disc")
        py += 95

        self._box(screen, px, py, bw, 75, "placeholder board actif")


    def _box(self, screen, x, y, w, h, label):
        box = pygame.Rect(x, y, w, h)
        pygame.draw.rect(screen, (22, 22, 42), box, border_radius=8)
        pygame.draw.rect(screen, (55, 55, 80), box, 1, border_radius=8)
        screen.blit(
            self.font_ui.render(label, True, (100, 100, 130)),
            (x + 12, y + 8)
        )
