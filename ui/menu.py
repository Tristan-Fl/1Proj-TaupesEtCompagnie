import pygame
from .utils import load_background

class main_menu_scene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 80)
        self.font_btn = pygame.font.Font(None, 28)
        self.bg_image = load_background(self.director.screen)

        self.btn_texts = ["PLAY", "THEMES", "SETTINGS", "CREDITS", "EXIT"]
        self.btn_rects = [
            pygame.Rect(100, 200, 300, 70),
            pygame.Rect(100, 290, 300, 70),
            pygame.Rect(100, 380, 300, 70),
            pygame.Rect(100, 470, 300, 70),
            pygame.Rect(100, 560, 300, 70)
        ]

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            mouse_pos = event.pos
            for i, rect in enumerate(self.btn_rects):
                if rect.collidepoint(mouse_pos):
                    if i == 0:
                        from ui.mode_menu import mode_menu_scene
                        self.director.change_scene(mode_menu_scene)
                    elif i == 1:
                        print("themes")
                    elif i == 2:
                        from ui.settings import settings_scene
                        self.director.change_scene(settings_scene)
                    elif i == 3:
                        print("credits")
                    elif i == 4:
                        self.director.running = False

    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
            self.bg_image = pygame.transform.scale(self.bg_image, screen.get_size())

        screen.blit(self.bg_image, (0, 0))

        title_surf = self.font_title.render("MENU", True, (240, 255, 255))
        screen.blit(title_surf, (100, 80))

        mouse_pos = pygame.mouse.get_pos()
        for i, rect in enumerate(self.btn_rects):
            glow = rect.inflate(12, 12)
            pygame.draw.rect(screen, (0, 200, 255, 30), glow, border_radius=20)

            color = (200, 255, 200) if rect.collidepoint(mouse_pos) else (131, 238, 255)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (0, 255, 255), rect, 3)

            text_surf = self.font_btn.render(self.btn_texts[i], True, (0, 0, 0))
            text_rect = text_surf.get_rect(center=rect.center)
            screen.blit(text_surf, text_rect)
