import pygame


class SettingsScene:
    def __init__(self, director):
        self.director = director
        self.font_title = pygame.font.Font(None, 80)
        self.font = pygame.font.Font(None, 32)
        self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
        self.bg_image = pygame.transform.scale(self.bg_image, self.director.screen.get_size())

        self.bg_image = pygame.transform.scale(self.bg_image, director.screen.get_size())
        self.back_rect = pygame.Rect(450, 550, 300, 70)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.back_rect.collidepoint(event.pos):
                from ui.menu import MainMenuScene
                self.director.change_scene(MainMenuScene)

    def update(self):
        pass

    def draw(self, screen):
        screen.blit(self.bg_image, (0, 0))

        title = self.font_title.render("SETTINGS", True, (255, 255, 255))
        title_rect = title.get_rect(center=(600, 200))
        screen.blit(title, title_rect)

        opt_texts = ["Language : Français", "Volume : 75%", "Fullscreen : Off"]
        for i, text in enumerate(opt_texts):
            txt_surf = self.font.render(text, True, (200, 220, 255))
            screen.blit(txt_surf, (400, 350 + i*60))

        mouse_pos = pygame.mouse.get_pos()
        color = (180, 120, 255) if self.back_rect.collidepoint(mouse_pos) else (120, 80, 200)
        pygame.draw.rect(screen, color, self.back_rect, border_radius=15)
        pygame.draw.rect(screen, (180, 140, 255), self.back_rect, 4, border_radius=15)
        back_txt = self.font.render("Return", True, (255, 255, 255))
        screen.blit(back_txt, (self.back_rect.centerx-55, self.back_rect.centery-20))
