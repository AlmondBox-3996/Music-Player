import threading
import time
from audio_engine import AudioEngine
from playlist_manager import PlaylistManager
from cache_manager import CacheManager
from controller import Controller

def cli_thread(playlist, cache, controller):
    while controller.running:
        try:
            cmd = input("Command (add <url>, play, pause, next, prev, shuffle on/off, exit): ").strip().split()
            if not controller.running:
                break
            if not cmd:
                continue
            if cmd[0] == 'add' and len(cmd) > 1:
                url = cmd[1]
                playlist.add_song(url)
                playlist.save_playlist('playlist.json')
                cache.preload_playlist([url])
                print("Added and downloading if needed")
            elif cmd[0] == 'play':
                controller.toggle_play_pause()
            elif cmd[0] == 'pause':
                controller.audio_engine.pause()
            elif cmd[0] == 'next':
                controller.next_track()
            elif cmd[0] == 'prev':
                controller.prev_track()
            elif cmd[0] == 'shuffle':
                if len(cmd) > 1 and cmd[1] == 'on':
                    playlist.set_shuffle(True)
                else:
                    playlist.set_shuffle(False)
                print(f"Shuffle {'on' if playlist.shuffle_mode else 'off'}")
            elif cmd[0] == 'exit':
                print("Thanks for using Music Player.")
                controller.exit_app()
                break
            else:
                print("Unknown command")
        except KeyboardInterrupt:
            print("\nThanks for using Music Player.")
            controller.exit_app()
            break

def main():
    audio = AudioEngine()
    playlist = PlaylistManager()
    cache = CacheManager()

    # Load playlist
    playlist.load_playlist('playlist.json')

    controller = Controller(audio, playlist, cache)

    # Preload cache
    urls = playlist.get_playlist()
    cache.preload_playlist(urls)

    # Start playback
    current = playlist.get_current()
    if current:
        path = cache.get_cached_path(current)
        if path:
            audio.load_and_play(path)
            # Queue next
            next_url = playlist.next_song()
            if next_url:
                next_path = cache.get_cached_path(next_url)
                if next_path:
                    audio.queue_next(next_path)
                playlist.prev_song()  # revert index

    # Start CLI thread
    threading.Thread(target=cli_thread, args=(playlist, cache, controller), daemon=True).start()

    # Run controller
    controller.run()

if __name__ == '__main__':
    main()
