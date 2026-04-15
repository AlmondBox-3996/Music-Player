# Lightweight Python Music Player

A high-performance, low-resource music player optimized for background playback during gaming. Supports YouTube Music via local caching.

## Features

- Background playback with minimal CPU usage (<5%)
- YouTube audio caching (download once, play locally)
- Playlist support with shuffle
- Global hotkeys for control
- System tray integration
- CLI for management
- Volume control
- Seamless track transitions

## Performance Optimizations

- Uses pygame-ce for efficient audio playback with low buffer size
- Event-driven architecture to avoid polling
- Pre-buffering and queuing of next tracks
- MP3 format for efficient storage and decoding
- Multithreading for downloads and UI
- No heavy GUI frameworks

## Requirements

- Python 3.14
- `pygame-ce` (installed from `requirements.txt`, imported in code as `pygame`)
- ffmpeg (for yt-dlp audio extraction)
- Windows (optimized for gaming)

## Installation

1. Install Python dependencies:
   ```
   py -3.14 -m pip install -r requirements.txt
   ```

2. Install ffmpeg:
   - Download from https://ffmpeg.org/download.html
   - Add to PATH

3. Run the player:
   ```
   py -3.14 main.py
   ```

## Python Version

This repo now prefers Python 3.14 via `.python-version`.

## Usage

### CLI Commands
- `add <youtube_url>`: Add song to playlist and start download
- `play`: Play/pause
- `pause`: Pause
- `next`: Next track
- `prev`: Previous track
- `shuffle on/off`: Toggle shuffle
- `exit`: Exit

### Hotkeys
- Ctrl+Alt+P: Play/Pause
- Ctrl+Alt+N: Next
- Ctrl+Alt+B: Previous
- Ctrl+Alt+=: Volume up
- Ctrl+Alt+-: Volume down

### System Tray
Right-click the tray icon for controls.

## Playlist Management

Edit `playlist.json` manually or use CLI to add songs.

Songs are downloaded to `cache/` directory as MP3.

## Architecture

- `audio_engine.py`: Handles playback with pygame
- `playlist_manager.py`: Manages playlists
- `cache_manager.py`: Downloads and caches YouTube audio
- `controller.py`: Input handling and UI
- `main.py`: Main entry point

## Notes

- Downloads happen in background threads
- Playback starts only when cached
- Designed for low-end systems
- No streaming; all local after initial download
