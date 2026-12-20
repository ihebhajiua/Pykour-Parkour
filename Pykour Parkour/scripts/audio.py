import pygame
import os


class AudioManager:
    def __init__(self, initial_volume=0.5):
        self.volume = initial_volume
        self.current_music = None
        self.sfx = {}

        for name in ('jump', 'death', 'switch'):
            path = f'data/sfx/{name}.wav'
            if os.path.exists(path):
                self.sfx[name] = pygame.mixer.Sound(path)
            else:
                print(f"Warning: Missing SFX file {path}")

        self.apply_volume()

    def set_volume(self, value):
        self.volume = round(max(0.0, min(1.0, value)), 2)
        self.apply_volume()

    def apply_volume(self):
        pygame.mixer.music.set_volume(self.volume)
        for sound in self.sfx.values():
            sound.set_volume(self.volume)

    def play_sfx(self, name):
        if name in self.sfx:
            self.sfx[name].play()

    def play_music(self, path, force_restart=False):
        if self.current_music == path and not force_restart:
            pygame.mixer.music.unpause()
            return
        if os.path.exists(path):
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self.volume)
            pygame.mixer.music.play(-1)
            self.current_music = path
        else:
            pygame.mixer.music.stop()
            self.current_music = None
            print(f"Warning: Missing music file {path}")

    def pause_music(self):
        pygame.mixer.music.pause()

    def unpause_music(self):
        pygame.mixer.music.unpause()
