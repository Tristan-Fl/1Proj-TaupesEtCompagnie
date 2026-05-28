import sys
import pygame

from ui.audio_manager import AudioManager
from ui.scenes.welcome import WelcomeScene
from ui.scenes.main_menu import MainMenuScene
from ui.scenes.mode import ModeMenuScene
from ui.scenes.players import PlayersScene
from ui.scenes.version import VersionsScene
from ui.scenes.orientation import OrientationScene
from ui.scenes.loading import LoadingScene
from ui.scenes.victory import VictoryScene
from ui.scenes.custom import CustomBoardsScene
from ui.scenes.settings import SettingsScene
from ui.scenes.game import GameScene
from ui.scenes.themes import ThemeScene
from ui.scenes.network import NetworkScene
from ui.scenes.settings_ia import LevelAI
from ui.scenes.credits import CreditsScene
from ui.scenes.guide import GuideScene
from ui.variable_ui import UIConfig
from ui.utils import Utils
from ui.translation import Translation


class Director:
    SCENES = {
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
        "game": GameScene,
        "themes": ThemeScene,
        "network": NetworkScene,
        "credits" : CreditsScene,
        "guide": GuideScene,
        "ai": LevelAI
    }

    def __init__(self):
        pygame.mixer.pre_init(44100, -16, 2, 512)
        pygame.init()

        self.__screen = pygame.display.set_mode((1200, 700))
        pygame.display.set_caption("Taupes et Compagnies")

        # ---- instances partagées (une seule fois pour tout le programme)
        self.trad = Translation()
        self.ui_config = UIConfig()
        self.utils = Utils(self)
        self.audio = AudioManager(self)


        self.__clock = pygame.time.Clock()
        self.__scene = None
        self.__current_scene_name = ""
        self.__running = True
        self.game_config = {}
        self.fullscreen = False
        self.__current_zoom = self.ui_config.menu_zoom
        self.__game_start = False
        self.__target_zoom = None

        # Network
        self.__host = False
        self.__code = None
        self.__network_client = None
        self.__player_name = None
        self.__saved_game_scene = None


    def set_start(self, start):
        self.__game_start = start

    def get_start(self):
        return self.__game_start

    def get_player_name(self):
        return self.__player_name

    def set_player_name(self, player_name):
        self.__player_name = player_name

    def get_screen(self):
        return self.__screen

    def get_zoom(self):
        return self.__current_zoom

    def get_host(self):
        return self.__host

    def set_host(self, host):
        self.__host = host

    def get_code(self):
        return self.__code

    def set_code(self, code):
        self.__code = code

    def get_network_client(self):
        return self.__network_client

    def set_network_client(self, network_client):
        self.__network_client = network_client

    def set_running_f(self):
        self.__running = False

    def next_language(self):
        self.trad.next_langage()

    def get_current_scene(self):
        return self.__current_scene_name

    def change_scene(self, scene_name):
        if scene_name == "settings" and self.__current_scene_name == "game":
            self.__saved_game_scene = self.__scene

        if scene_name == "game" and self.__saved_game_scene is not None and self.__game_start:
            self.__scene = self.__saved_game_scene
            self.__current_scene_name = "game"
            self.__target_zoom = getattr(self.ui_config, "game_zoom", 1.0)
            current_theme = self.ui_config.current_theme
            self.audio.play_music(self.ui_config.get_theme_music(current_theme))
            self.__scene.on_resume()
            return

        if scene_name == "game" and not self.game_config.get("network", False):
            self.game_config.pop("network", None)
            self.game_config.pop("client", None)
            self.game_config.pop("network_error", None)

        scene_class = self.SCENES[scene_name]
        self.__current_scene_name = scene_name
        self.__scene = scene_class(self)
        self.__target_zoom = getattr(self.ui_config, f"{scene_name}_zoom", 1.0)

        if scene_name in ("game", "victory", "main"):
            self.__saved_game_scene = None

        if scene_name in ("version", "network", "main"):
            self.game_config.pop("network", None)
            self.game_config.pop("client", None)
            self.game_config.pop("network_error", None)
            self.game_config.pop("player_list", None)

        if scene_name == "victory":
            self.audio.play_music("ui/assets/audio/music/victory.mp3", loops=0)
        else:
            current_theme = self.ui_config.current_theme
            self.audio.play_music(self.ui_config.get_theme_music(current_theme))

    def loop(self):
        while self.__running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.__running = False
                elif self.__scene:
                    self.__scene.handle_event(event)

            if self.__scene:
                self.__current_zoom += (self.__target_zoom - self.__current_zoom) * 0.08
                self.__scene.update()
                self.__scene.draw(self.__screen)

            pygame.display.flip()
            self.__clock.tick(120)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    director = Director()
    director.change_scene("welcome")
    director.loop()