import sys
import pygame
from ui.welcome import welcome_scene, welcome_scene
from ui.menu import main_menu_scene


class Director:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1200, 700))
        pygame.display.set_caption("Taupes et Compagnies")
        self.clock = pygame.time.Clock()
        self.scene = None
        self.running = True
        self.game_config = {}
        self.fullscreen = False

    def change_scene(self, scene_class):
        self.scene = scene_class(self)

    def loop(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif self.scene:
                    self.scene.handle_event(event)

            if self.scene:
                self.scene.update()
                self.scene.draw(self.screen)

            pygame.display.flip()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    director = Director()
    director.change_scene(welcome_scene)
    director.loop()
