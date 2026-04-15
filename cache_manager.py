import os
import shutil
import threading
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

import yt_dlp
from mutagen.mp3 import HeaderNotFoundError, MP3


class YtDlpLogger:
    def debug(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        print(msg)


class CacheManager:
    def __init__(self, cache_dir='cache'):
        self.cache_dir = cache_dir
        os.makedirs(self.cache_dir, exist_ok=True)
        self.downloading = set()  # set of urls being downloaded
        self.ydl_logger = YtDlpLogger()
        self.ffmpeg_warning_shown = False
        self.ffmpeg_location = self.find_ffmpeg_location()

    def find_ffmpeg_location(self):
        ffmpeg_path = shutil.which("ffmpeg")
        ffprobe_path = shutil.which("ffprobe")
        if ffmpeg_path and ffprobe_path:
            return os.path.dirname(ffmpeg_path)

        winget_bin = os.path.join(
            os.environ.get("LOCALAPPDATA", ""),
            "Microsoft",
            "WinGet",
            "Packages",
            "Gyan.FFmpeg_Microsoft.Winget.Source_8wekyb3d8bbwe",
        )
        if os.path.isdir(winget_bin):
            for root, _, files in os.walk(winget_bin):
                if "ffmpeg.exe" in files and "ffprobe.exe" in files:
                    return root

        return None

    def has_ffmpeg(self):
        return bool(self.ffmpeg_location)

    def ensure_ffmpeg(self):
        if self.has_ffmpeg():
            return True
        if not self.ffmpeg_warning_shown:
            print("ffmpeg and ffprobe are required to convert downloads to MP3. Install ffmpeg and add it to PATH.")
            self.ffmpeg_warning_shown = True
        return False

    def normalize_url(self, url):
        parsed = urlparse(url)
        host = parsed.netloc.lower()

        if "youtube.com" in host or "youtu.be" in host:
            if "youtu.be" in host:
                video_id = parsed.path.lstrip("/").split("/")[0]
            else:
                video_id = parse_qs(parsed.query).get("v", [None])[0]

            if video_id:
                clean_query = urlencode({"v": video_id})
                return urlunparse(("https", "www.youtube.com", "/watch", "", clean_query, ""))

        return url

    def get_video_id(self, url):
        url = self.normalize_url(url)
        try:
            with yt_dlp.YoutubeDL({
                'quiet': True,
                'no_warnings': True,
                'logger': self.ydl_logger,
                'noplaylist': True,
            }) as ydl:
                info = ydl.extract_info(url, download=False)
                return info['id']
        except:
            return None

    def is_valid_mp3(self, path):
        if not os.path.exists(path):
            return False
        try:
            audio = MP3(path)
            return bool(getattr(audio.info, "length", 0))
        except (HeaderNotFoundError, OSError):
            return False

    def get_cached_path(self, url):
        url = self.normalize_url(url)
        video_id = self.get_video_id(url)
        if not video_id:
            return None
        filename = f"{video_id}.mp3"
        path = os.path.join(self.cache_dir, filename)
        if self.is_valid_mp3(path):
            return path

        if os.path.exists(path):
            try:
                os.remove(path)
            except OSError:
                return None

        # Start download in thread
        if url not in self.downloading:
            self.downloading.add(url)
            threading.Thread(target=self._download, args=(url, path)).start()
        return None  # Not ready yet

    def _download(self, url, path):
        if not self.ensure_ffmpeg():
            self.downloading.discard(url)
            return
        try:
            ydl_opts = {
                'outtmpl': os.path.splitext(path)[0] + '.%(ext)s',
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'final_ext': 'mp3',
                'quiet': True,
                'no_warnings': True,
                'logger': self.ydl_logger,
                'noplaylist': True,
                'ffmpeg_location': self.ffmpeg_location,
            }
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
        except Exception as e:
            print(f"Download failed for {url}: {e}")
        finally:
            self.downloading.discard(url)

    def is_downloading(self, url):
        return url in self.downloading

    def preload_playlist(self, urls):
        for url in urls:
            if not self.get_cached_path(url):
                # Will start download
                pass
