import os
import pygame


class AudioManager:
    def __init__(self, director):
        self.__director = director
        self.__utils = director.utils

        self.__music_volume = 0.4
        self.__sfx_volume = 0.2
        self.__current_music = None
        self.__sounds = {}

        self.__load_sounds()

    def get_music_volume(self):
        return self.__music_volume

    def get_sfx_volume(self):
        return self.__sfx_volume

    def __load_sounds(self):
        sound_files = {
            "hover": "ui/assets/audio/sfx/hover.wav",
            "click": "ui/assets/audio/sfx/click.wav",
            "place": "ui/assets/audio/sfx/place.wav",
            "move": "ui/assets/audio/sfx/move.wav",
            "disk": "ui/assets/audio/sfx/disk.wav",
            "special": "ui/assets/audio/sfx/special.wav",
            "hole": "ui/assets/audio/sfx/hole.wav",
            "win": "ui/assets/audio/sfx/win.wav",
        }

        for key, rel_path in sound_files.items():
            path = self.__utils.get_path(rel_path)
            if os.path.isfile(path):
                sound = pygame.mixer.Sound(path)
                sound.set_volume(self.__sfx_volume)
                self.__sounds[key] = sound

    def play_sfx(self, name):
        if self.__director.get_current_scene() == "network":
            return
        sound = self.__sounds.get(name)
        if sound:
            sound.play()

    def play_music(self, rel_path, loops=-1):
        path = self.__utils.get_path(rel_path)
        if not os.path.isfile(path):
            return
        if self.__current_music == path:
            return

        self.__current_music = path
        pygame.mixer.music.load(path)
        pygame.mixer.music.set_volume(self.__music_volume)
        pygame.mixer.music.play(loops)

    def stop_music(self):
        pygame.mixer.music.stop()
        self.__current_music = None

    def set_music_volume(self, volume):
        self.__music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.__music_volume)

    def set_sfx_volume(self, volume):
        self.__sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.__sounds.values():
            sound.set_volume(self.__sfx_volume)