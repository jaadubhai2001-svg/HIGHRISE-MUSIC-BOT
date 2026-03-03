import asyncio
from utils import Logger, Config

class YouTubeClient:
    def __init__(self, config):
        self.config = config

    async def search(self, query):
        import yt_dlp
        ydl_opts = {
            'quiet': True,
            'extract_flat': True,
            'default_search': 'ytsearch5',
            'no_warnings': True,
            'nocheckcertificate': True,
            'ignoreerrors': True,
            'format': 'bestaudio/best',
        }
        try:
            # If the query is already a URL, yt-dlp handles it correctly
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                loop = asyncio.get_event_loop()
                # Run blocking operation in executor
                info = await loop.run_in_executor(None, lambda: ydl.extract_info(query, download=False))
                
                if not info:
                    return []
                
                # If it's a direct video link, info might not have 'entries'
                if 'entries' in info:
                    entries = info['entries']
                else:
                    entries = [info]
                
                filtered = []
                for r in entries:
                    if not r: continue
                    # Ensure we have an ID or URL to play
                    video_id = r.get('id') or r.get('url') or r.get('webpage_url')
                    if video_id:
                        filtered.append({
                            'id': video_id,
                            'title': r.get('title', 'Unknown Title'),
                            'url': r.get('webpage_url') or r.get('url') or video_id
                        })
                return filtered[:5]
        except Exception as e:
            Logger.error(f"YouTube search error: {e}")
            return []

    async def get_audio_url(self, video_id_or_url):
        import yt_dlp
        # Use more aggressive options to get the URL
        ydl_opts = {
            'quiet': True,
            'format': 'bestaudio/best',
            'no_warnings': True,
            'nocheckcertificate': True,
            'ignoreerrors': True,
            'force_generic_extractor': False,
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                loop = asyncio.get_event_loop()
                info = await loop.run_in_executor(None, lambda: ydl.extract_info(video_id_or_url, download=False))
                if info:
                    # Prefer 'url' which is the direct stream link
                    return info.get('url') or info.get('webpage_url')
                return None
        except Exception as e:
            Logger.error(f"YouTube extract error: {e}")
            return None
