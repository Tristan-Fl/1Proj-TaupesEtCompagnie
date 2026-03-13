import sys
import pygame

from ui.variable_ui import UIConfig

class Director:
    # MOTEUR PRINCIPAL: Gère scènes, zoom, config, boucle jeu

    def __init__(self):
        from ui.scenes.welcome import WelcomeScene
        from ui.scenes.main_menu import MainMenuScene
        from ui.scenes.mode import ModeMenuScene
        from ui.scenes.players import PlayersScene
        from ui.scenes.version import VersionsScene
        from ui.scenes.orientation import OrientationScene
        from ui.scenes.loading import LoadingScene
        from ui.scenes.victory import VictoryScene
        from ui.scenes.custom import CustomBoardsScene
        from ui.scenes.game import GameScene
        from ui.scenes.settings import SettingsScene

        self.__scenes = {
            "welcome": WelcomeScene,
            "main": MainMenuScene,
            "mode": ModeMenuScene,
            "players": PlayersScene,
            "version": VersionsScene,
            "orientation": OrientationScene,
            "loading": LoadingScene,
            "victory": VictoryScene,
            "custom": CustomBoardsScene,
            "settings": SettingsScene,
            "game": GameScene
        }

        pygame.init()
        self.__screen = pygame.display.set_mode((1200, 700))  # Résolution par défaut
        pygame.display.set_caption("Taupes et Compagnies")

        self.__ui_config = UIConfig()

        self.__clock = pygame.time.Clock()  # 60 FPS
        self.__scene = None
        self.__running = True
        self.__game_config = {}  # Stocke mode/players/boards/version
        self.__fullscreen = False
        self.__current_zoom = self.__ui_config.current_zoom
        self.__target_zoom = self.__ui_config.target_zoom

    def get_screen(self):
        return self.__screen

    def set_screen(self, value):
        self.__screen = value

    def get_zoom(self):
        return self.__current_zoom

    def change_scene(self, scene_name):
        # Passe à nouvelle scène + définit son zoom cible
        scene_class = self.__scenes[scene_name]
        self.__scene = scene_class(self)
        self.__target_zoom = getattr(scene_class, "ZOOM_TARGET", 1.0)

    def loop(self):
        while self.__running:  # Boucle principale 60 FPS
            # ÉVÉNEMENTS: Quitter ou passer à scène
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.__running = False
                elif self.__scene:
                    self.__scene.handle_event(event)

            if self.__scene:
                # ZOOM FLUIDE: Interpolation vers target_zoom
                self.__current_zoom += (self.__target_zoom - self.__current_zoom) * 0.08
                self.__scene.update()  # Logique scène
                self.__scene.draw(self.__screen)  # Rendu

            pygame.display.flip()  # Rafraîchit écran
            self.__clock.tick(120)  # Limite 120 FPS

        pygame.quit()
        sys.exit()


# LANCEUR
if __name__ == "__main__":
    director = Director()
    director.change_scene("welcome")
    director.loop()