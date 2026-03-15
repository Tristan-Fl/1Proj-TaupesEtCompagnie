import pygame
from ui.utils import load_background
from ui.variable_ui import UIConfig
from ui.utils import draw_background_zoomed


class WelcomeScene:
    def __init__(self, director):
        self.__director = director  # Gestionnaire scènes global
        self.__title_font = pygame.font.Font(None, 90)  # Police titre gros
        self.__text_font = pygame.font.Font(None, 32)  # Police message
        self.__alpha = 0  # Opacité animation clignotement
        self.__bg_image = load_background(self.__director.get_screen())

        self.__ui_config = UIConfig()
        self.__ZOOM_TARGET = self.__ui_config.welcome_zoom  # Zoom fixe pour cette scène

    def get_zoom_target(self):
        return self.__ZOOM_TARGET


    def handle_event(self, event):
        # N'importe quel appui touche/clic → scenes principal
        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            self.__director.change_scene("main")

    def update(self):
        # Animation: message clignote (0→255→0...)
        self.__alpha = (self.__alpha + 1.5) % 255

    def draw(self, screen):
        # Adapte fond si redimensionné
        if self.__bg_image.get_size() != screen.get_size():
            self.__bg_image = load_background(screen)

        # Fond zoomé selon director
        draw_background_zoomed(screen, self.__bg_image, self.__director.get_zoom())

        w, h = screen.get_size()

        # Titre centré haut (35% hauteur)
        title_surf = self.__title_font.render("TAUPES ET COMPAGNIES", True, (240, 255, 255))
        title_rect = title_surf.get_rect(center=(w // 2, int(h * 0.35)))
        screen.blit(title_surf, title_rect)

        # Message bas clignotant (72% hauteur)
        msg_surf = self.__text_font.render("Press a key to enter...", True, (240, 255, 255))
        msg_surf.set_alpha(int(self.__alpha))  # Applique opacité animée
        msg_rect = msg_surf.get_rect(center=(w // 2, int(h * 0.72)))
        screen.blit(msg_surf, msg_rect)
