import os
import pygame

class AudioEngine:
    def __init__(self):
        # This app uses pygame for audio only, but end-of-track events still rely
        # on the event subsystem. Use SDL's dummy video driver so event polling
        # works without creating a visible window.
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        if not pygame.get_init():
            pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((1, 1), pygame.HIDDEN)

        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)  # Low buffer for responsiveness
        self.volume = 0.5
        self.set_volume(self.volume)
        self.current_file = None
        self.playing = False
        self.paused = False
        self.end_event = pygame.USEREVENT + 1
        pygame.mixer.music.set_endevent(self.end_event)

    def load_and_play(self, file_path):
        if self.current_file != file_path:
            pygame.mixer.music.load(file_path)
            self.current_file = file_path
        pygame.mixer.music.play()
        self.playing = True
        self.paused = False

    def pause(self):
        if self.playing and not self.paused:
            pygame.mixer.music.pause()
            self.paused = True

    def unpause(self):
        if self.playing and self.paused:
            pygame.mixer.music.unpause()
            self.paused = False

    def stop(self):
        pygame.mixer.music.stop()
        self.playing = False
        self.paused = False

    def queue_next(self, file_path):
        pygame.mixer.music.queue(file_path)

    def set_volume(self, vol):
        self.volume = max(0.0, min(1.0, vol))
        pygame.mixer.music.set_volume(self.volume)

    def get_volume(self):
        return self.volume

    def is_playing(self):
        return self.playing and not self.paused

    def get_pos(self):
        return pygame.mixer.music.get_pos() / 1000.0  # in seconds

    def check_end_event(self):
        for event in pygame.event.get():
            if event.type == self.end_event:
                return True
        return False

    def cleanup(self):
        if pygame.display.get_init():
            pygame.display.quit()
        pygame.mixer.quit()
