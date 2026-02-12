import pygame



class WelcomeScene:
    def __init__(self, director):
        self.director = director
        self.title_font = pygame.font.Font(None, 90)
        self.text_font = pygame.font.Font(None, 32)
        self.clock = pygame.time.Clock()
        self.alpha = 0
        self.bg_image = pygame.image.load("ui/assets/bg/spy_bg.png")
        self.bg_image = pygame.transform.scale(self.bg_image, self.director.screen.get_size())

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            from ui.menu import MainMenuScene
            self.director.change_scene(MainMenuScene)

    def update(self):
        self.alpha = (self.alpha + 1.5) % 255

    def draw(self, screen):
        screen.blit(self.bg_image, (0, 0))

        title_surf = self.title_font.render("TAUPES ET COMPAGNIES", True, (240, 255, 255))
        title_rect = title_surf.get_rect(center=(600, 250))
        screen.blit(title_surf, title_rect)

        msg_surf = self.text_font.render("Press a key to enter...", True, (240, 255, 255))
        msg_surf.set_alpha(int(self.alpha))
        msg_rect = msg_surf.get_rect(center=(600, 500))
        screen.blit(msg_surf, msg_rect)
