import pygame
from .utils import load_background

class SettingsScene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 80)
        self.font = pygame.font.Font(None, 32)
        self.bg_image = load_background(self.director.screen)

        self.is_fullscreen = self.director.fullscreen if hasattr(self.director, 'fullscreen') else False

        self.fullscreen_rect = pygame.Rect(400, 410, 400, 50)  # Zone "Fullscreen : On/Off"
        self.back_rect = pygame.Rect(450, 550, 300, 70)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.fullscreen_rect.collidepoint(event.pos):
                self.toggle_fullscreen()

            # Back
            if self.back_rect.collidepoint(event.pos):
                from .menu import MainMenuScene
                self.director.change_scene(MainMenuScene)

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.director.fullscreen = self.is_fullscreen

        if self.is_fullscreen:
            self.director.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.director.screen = pygame.display.set_mode((1200, 700))

        self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
        self.bg_image = pygame.transform.scale(self.bg_image, self.director.screen.get_size())

    def update(self):
        pass

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
            self.bg_image = pygame.transform.scale(self.bg_image, screen.get_size())

        screen.blit(self.bg_image, (0, 0))

        title = self.font_title.render("SETTINGS", True, (255, 255, 255))
        title_rect = title.get_rect(center=(screen.get_width() // 2, 200))
        screen.blit(title, title_rect)

        opt_texts = [
            "Language : Français",
            "Volume : 75%"
        ]
        for i, text in enumerate(opt_texts):
            txt_surf = self.font.render(text, True, (200, 220, 255))
            screen.blit(txt_surf, (400, 350 + i * 60))

        color = (100, 255, 100) if self.is_fullscreen else (255, 100, 100)
        txt_surf = self.font.render(True, color)
        screen.blit(txt_surf, (400, 410))

        mouse_pos = pygame.mouse.get_pos()
        if self.fullscreen_rect.collidepoint(mouse_pos):
            pygame.draw.rect(screen, (255, 255, 255), self.fullscreen_rect, 2)


        color = (180, 120, 255) if self.back_rect.collidepoint(mouse_pos) else (120, 80, 200)
        pygame.draw.rect(screen, color, self.back_rect, border_radius=15)
        pygame.draw.rect(screen, (180, 140, 255), self.back_rect, 4, border_radius=15)
        back_txt = self.font.render("Return", True, (255, 255, 255))
        screen.blit(back_txt, (self.back_rect.centerx - 55, self.back_rect.centery - 20))
