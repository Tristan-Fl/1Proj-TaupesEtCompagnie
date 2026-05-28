import os
import pygame


class AudioManager:
    """
    Audio manager of the game.

    Handles background music, sound effects,
    audio loading and volume management.

    Sound effects are automatically loaded during initialization
    and can be played by name.

    Attributes:
        __director: Reference to the main director.
        __utils: Utility manager used for asset paths.

        __music_volume (float): Current background music volume.
        __sfx_volume (float): Current sound effects volume.

        __current_music (str | None): Currently playing music path.
        __sounds (dict): Loaded sound effects indexed by name.
    """
    def __init__(self, director):
        """
        Initializes the audio manager and loads sound effects.

        Args:
            director: The director managing the game systems.
        """
        self.__director = director
        self.__utils = director.utils

        self.__music_volume = 0.4
        self.__sfx_volume = 0.2
        self.__current_music = None
        self.__sounds = {}

        self.load_sounds()

    def get_music_volume(self):
        """
        Returns the current music volume.

        Returns:
            float: Current music volume.
        """
        return self.__music_volume

    def get_sfx_volume(self):
        """
        Returns the current sound effects volume.

        Returns:
            float: Current sound effects volume.
        """
        return self.__sfx_volume

    def load_sounds(self):
        """
        Loads all sound effects used by the game.

        Each sound is loaded from the assets folder,
        assigned its default volume and stored in __sounds.
        """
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
        """
        Plays a sound effect by name.

        Sound effects are disabled during multiplayer network scenes.

        Args:
            name (str): Name of the sound effect to play.
        """
        if self.__director.get_current_scene() == "network":
            return
        sound = self.__sounds.get(name)
        if sound:
            sound.play()

    def play_music(self, rel_path, loops=-1):
        """
        Plays background music from the given relative path.

        Prevents restarting the same music if it is already playing.

        Args:
            rel_path (str): Relative path of the music file.
            loops (int): Number of playback loops (-1 for infinite loop).
        """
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
        """
        Stops the currently playing background music.
        """
        pygame.mixer.music.stop()
        self.__current_music = None

    def set_music_volume(self, volume):
        """
        Updates the background music volume.

        The volume value is automatically clamped
        between 0.0 and 1.0.

        Args:
            volume (float): New music volume.
        """
        self.__music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.__music_volume)

    def set_sfx_volume(self, volume):
        """
        Updates the sound effects volume.

        The volume value is automatically clamped
        between 0.0 and 1.0.

        Args:
            volume (float): New sound effects volume.
        """
        self.__sfx_volume = max(0.0, min(1.0, volume))
        for sound in self.__sounds.values():
            sound.set_volume(self.__sfx_volume)