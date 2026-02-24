import pygame
from .utils import load_background

class welcome_scene:
    ZOOM_TARGET = 1.0
    def __init__(self, director):
        self.director = director
        self.title_font = pygame.font.Font(None, 90)
        self.text_font = pygame.font.Font(None, 32)
        self.alpha = 0
        self.bg_image = load_background(self.director.screen)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            from .menu import main_menu_scene
            self.director.change_scene(main_menu_scene)

    def update(self):
        self.alpha = (self.alpha + 1.5) % 255

    def draw(self, screen):
        if self.bg_image.get_size() != screen.get_size():
            self.bg_image = load_background(screen)

        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self.bg_image, self.director.current_zoom)

        w, h = screen.get_size()

        title_surf = self.title_font.render("TAUPES ET COMPAGNIES", True, (240, 255, 255))
        title_rect = title_surf.get_rect(center=(w // 2, int(h * 0.35)))
        screen.blit(title_surf, title_rect)

        msg_surf = self.text_font.render("Press a key to enter...", True, (240, 255, 255))
        msg_surf.set_alpha(int(self.alpha))
        msg_rect = msg_surf.get_rect(center=(w // 2, int(h * 0.72)))
        screen.blit(msg_surf, msg_rect)
