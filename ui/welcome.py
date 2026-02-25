import pygame
from .utils import load_background


class welcome_scene:
    ZOOM_TARGET = 1.0  # Zoom fixe pour cette scène

    def __init__(self, director):
        self.director = director  # Gestionnaire scènes global
        self._title_font = pygame.font.Font(None, 90)  # Police titre gros
        self._text_font = pygame.font.Font(None, 32)  # Police message
        self._alpha = 0  # Opacité animation clignotement
        self._bg_image = load_background(self.director.screen)  # Fond écran

    def handle_event(self, event):
        # N'importe quel appui touche/clic → menu principal
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            from .menu import main_menu_scene
            self.director.change_scene(main_menu_scene)

    def update(self):
        # Animation: message clignote (0→255→0...)
        self._alpha = (self._alpha + 1.5) % 255

    def draw(self, screen):
        # Adapte fond si redimensionné
        if self._bg_image.get_size() != screen.get_size():
            self._bg_image = load_background(screen)

        # Fond zoomé selon director
        from .utils import draw_background_zoomed
        draw_background_zoomed(screen, self._bg_image, self.director.current_zoom)

        w, h = screen.get_size()

        # Titre centré haut (35% hauteur)
        title_surf = self._title_font.render("TAUPES ET COMPAGNIES", True, (240, 255, 255))
        title_rect = title_surf.get_rect(center=(w // 2, int(h * 0.35)))
        screen.blit(title_surf, title_rect)

        # Message bas clignotant (72% hauteur)
        msg_surf = self._text_font.render("Press a key to enter...", True, (240, 255, 255))
        msg_surf.set_alpha(int(self._alpha))  # Applique opacité animée
        msg_rect = msg_surf.get_rect(center=(w // 2, int(h * 0.72)))
        screen.blit(msg_surf, msg_rect)
