import json
import random
import os

class PlaylistManager:
    def __init__(self, cache_dir='cache'):
        self.cache_dir = cache_dir
        self.playlist = []  # list of URLs
        self.current_index = 0
        self.shuffle_mode = False

    def load_playlist(self, file_path):
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                data = json.load(f)
                self.playlist = data.get('playlist', [])
                self.current_index = data.get('current_index', 0)
                self.shuffle_mode = data.get('shuffle', False)

    def save_playlist(self, file_path):
        data = {
            'playlist': self.playlist,
            'current_index': self.current_index,
            'shuffle': self.shuffle_mode
        }
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=4)

    def add_song(self, url):
        if url not in self.playlist:
            self.playlist.append(url)

    def remove_song(self, index):
        if 0 <= index < len(self.playlist):
            del self.playlist[index]
            if self.current_index >= index and self.current_index > 0:
                self.current_index -= 1

    def get_current(self):
        if self.playlist:
            return self.playlist[self.current_index]
        return None

    def next_song(self):
        if self.playlist:
            if self.shuffle_mode:
                self.current_index = random.randint(0, len(self.playlist) - 1)
            else:
                self.current_index = (self.current_index + 1) % len(self.playlist)
        return self.get_current()

    def prev_song(self):
        if self.playlist:
            if self.shuffle_mode:
                self.current_index = random.randint(0, len(self.playlist) - 1)
            else:
                self.current_index = (self.current_index - 1) % len(self.playlist)
        return self.get_current()

    def set_shuffle(self, enabled):
        self.shuffle_mode = enabled

    def get_playlist(self):
        return self.playlist[:]

    def set_current_index(self, index):
        if 0 <= index < len(self.playlist):
            self.current_index = index