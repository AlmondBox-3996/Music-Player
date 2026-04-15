import threading
import time
from pynput import keyboard
import pystray
from PIL import Image
import pygame

class Controller:
    def __init__(self, audio_engine, playlist_manager, cache_manager):
        self.audio_engine = audio_engine
        self.playlist = playlist_manager
        self.cache = cache_manager
        self.hotkeys = {
            '<ctrl>+<alt>+p': self.toggle_play_pause,
            '<ctrl>+<alt>+n': self.next_track,
            '<ctrl>+<alt>+b': self.prev_track,
            '<ctrl>+<alt>+=': self.volume_up,
            '<ctrl>+<alt>+_': self.volume_down,
        }
        self.tray_icon = None
        self.hotkey_listener = None
        self.running = True
        self.setup_tray()

    def setup_hotkeys(self):
        def on_press(key):
            pass

        self.hotkey_listener = keyboard.GlobalHotKeys(self.hotkeys)
        self.hotkey_listener.start()

    def setup_tray(self):
        # Create a simple icon
        image = Image.new('RGB', (64, 64), color='blue')
        menu = pystray.Menu(
            pystray.MenuItem('Play/Pause', self.toggle_play_pause),
            pystray.MenuItem('Next', self.next_track),
            pystray.MenuItem('Previous', self.prev_track),
            pystray.MenuItem('Exit', self.exit_app)
        )
        self.tray_icon = pystray.Icon('music_player', image, 'Music Player', menu)

    def toggle_play_pause(self):
        if self.audio_engine.is_playing():
            self.audio_engine.pause()
        else:
            current = self.playlist.get_current()
            if current:
                path = self.cache.get_cached_path(current)
                if path:
                    self.audio_engine.load_and_play(path)
                else:
                    print("Song not cached yet")

    def next_track(self):
        next_url = self.playlist.next_song()
        if next_url:
            path = self.cache.get_cached_path(next_url)
            if path:
                self.audio_engine.load_and_play(path)
                # Queue next if available
                next_next = self.playlist.next_song()
                if next_next:
                    next_path = self.cache.get_cached_path(next_next)
                    if next_path:
                        self.audio_engine.queue_next(next_path)
                    self.playlist.prev_song()  # revert
            else:
                print("Next song not cached")

    def prev_track(self):
        prev_url = self.playlist.prev_song()
        if prev_url:
            path = self.cache.get_cached_path(prev_url)
            if path:
                self.audio_engine.load_and_play(path)
            else:
                print("Prev song not cached")

    def volume_up(self):
        vol = self.audio_engine.get_volume()
        self.audio_engine.set_volume(vol + 0.1)

    def volume_down(self):
        vol = self.audio_engine.get_volume()
        self.audio_engine.set_volume(vol - 0.1)

    def exit_app(self, *args):
        if not self.running:
            return

        self.running = False

        if self.hotkey_listener:
            self.hotkey_listener.stop()

        if self.tray_icon:
            self.tray_icon.stop()

        self.audio_engine.stop()
        self.audio_engine.cleanup()

    def run(self):
        threading.Thread(target=self.setup_hotkeys, daemon=True).start()
        threading.Thread(target=self.tray_icon.run, daemon=True).start()
        while self.running:
            if self.audio_engine.check_end_event():
                self.next_track()
            time.sleep(0.1)  # Low CPU sleep
