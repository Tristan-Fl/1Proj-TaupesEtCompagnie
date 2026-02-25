import sys
import pygame
from ui.welcome import welcome_scene
from ui.utils import load_background
from ui.menu import main_menu_scene


class Director:
    # MOTEUR PRINCIPAL: Gère scènes, zoom, config, boucle jeu

    def __init__(self):
        pygame.init()
        self._screen = pygame.display.set_mode((1200, 700))  # Résolution par défaut
        pygame.display.set_caption("Taupes et Compagnies")
        self._clock = pygame.time.Clock()  # 60 FPS
        self.scene = None
        self.running = True
        self.game_config = {}  # Stocke mode/players/boards/version
        self.fullscreen = False
        self.current_zoom = 1.0
        self.target_zoom = 1.0  # Zoom cible par scène

    @property
    def screen(self):
        return self._screen

    @screen.setter
    def screen(self, value):
        self._screen = value

    def change_scene(self, scene_class):
        # Passe à nouvelle scène + définit son zoom cible
        self.scene = scene_class(self)
        self.target_zoom = getattr(scene_class, "ZOOM_TARGET", 1.0)

    def loop(self):
        while self.running:  # Boucle principale 60 FPS
            # ÉVÉNEMENTS: Quitter ou passer à scène
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif self.scene:
                    self.scene.handle_event(event)

            if self.scene:
                # ZOOM FLUIDE: Interpolation vers target_zoom
                self.current_zoom += (self.target_zoom - self.current_zoom) * 0.08
                self.scene.update()  # Logique scène
                self.scene.draw(self._screen)  # Rendu

            pygame.display.flip()  # Rafraîchit écran
            self._clock.tick(120)  # Limite 120 FPS

        pygame.quit()
        sys.exit()


# LANCEUR
if __name__ == "__main__":
    director = Director()
    director.change_scene(welcome_scene)
    director.loop()
