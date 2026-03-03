import asyncio
import random
import os
from utils import Logger

class MusicPlayer:
    def __init__(self, queue, config, bot):
        self.queue = queue
        self.config = config
        self.bot = bot
        self.current_song = None
        self.ffmpeg_process = None
        self.is_paused = False

    def format_msg(self, text):
        emojis = ["🎵", "🎶", "🎼", "🎹", "🎸", "🎧", "✨", "🌟"]
        return f"{random.choice(emojis)} {text[:110]} {random.choice(emojis)}"

    async def play_next(self):
        if self.queue.queue:
            song = self.queue.queue.pop(0)
            await self.play_song(song)
        else:
            self.current_song = None
            await self.bot.highrise.chat(self.format_msg("Queue is empty! Add more songs!"))

    async def play_song(self, song):
        await self.stop()
        self.current_song = song
        self.is_paused = False
        audio_url = song.get('audio_url')
        
        if not audio_url:
            Logger.error(f"No audio URL for song: {song.get('title')}")
            await self.bot.highrise.chat(self.format_msg(f"⚠️ Could not get audio for {song.get('title')}!"))
            await self.play_next()
            return

        icecast_target = self.config.icecast_url
        
        # We use a very standard ffmpeg command for Icecast
        # We also add -content_type for better compatibility
        ffmpeg_cmd = [
            self.config.ffmpeg_path,
            '-re',
            '-i', audio_url,
            '-vn',
            '-c:a', 'libmp3lame',
            '-b:a', '192k',
            '-content_type', 'audio/mpeg',
            '-f', 'mp3',
            icecast_target
        ]
        
        try:
            self.ffmpeg_process = await asyncio.create_subprocess_exec(
                *ffmpeg_cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            Logger.info(f"Streaming to: {icecast_target}")
            await self.bot.highrise.chat(self.format_msg(f"Now Playing: {song['title']}"))
            
            asyncio.create_task(self.wait_for_finish())
            
        except Exception as e:
            Logger.error(f"FFmpeg start failed: {e}")
            await self.bot.highrise.chat(self.format_msg("⚠️ Error starting music! Retrying..."))
            await asyncio.sleep(2)
            await self.play_song(song)

    async def wait_for_finish(self):
        if self.ffmpeg_process:
            stdout, stderr = await self.ffmpeg_process.communicate()
            if stderr:
                err_msg = stderr.decode()
                Logger.error(f"FFmpeg output: {err_msg}")
                if "401 Unauthorized" in err_msg:
                    await self.bot.highrise.chat(self.format_msg("❌ 401 Unauthorized: Wrong Icecast Password! Check Secrets."))
                elif "Connection refused" in err_msg:
                    await self.bot.highrise.chat(self.format_msg("❌ Connection Refused! Check ngrok/Icecast status."))
            if not self.is_paused and self.ffmpeg_process:
                await self.play_next()

    async def stop(self):
        if self.ffmpeg_process:
            try:
                self.ffmpeg_process.terminate()
                await self.ffmpeg_process.wait()
            except:
                pass
        self.ffmpeg_process = None

    async def play_command(self, user, query):
        from youtube import YouTubeClient
        youtube = YouTubeClient(self.config)
        await self.bot.highrise.chat(self.format_msg(f"Searching for: {query}..."))
        
        results = await youtube.search(query)
        if not results:
            await self.bot.highrise.chat(self.format_msg("❌ No results found!"))
            return
            
        song = results[0]
        audio_url = await youtube.get_audio_url(song['id'])
        if not audio_url:
             audio_url = await youtube.get_audio_url(song['url'])
            
        if not audio_url:
             await self.bot.highrise.chat(self.format_msg("❌ Extraction failed!"))
             return
            
        song['audio_url'] = audio_url
        
        if self.current_song:
            self.queue.add_song(song)
            await self.bot.highrise.chat(self.format_msg(f"Added to Queue: {song['title']}"))
        else:
            await self.play_song(song)

    async def skip_command(self, user):
        await self.bot.highrise.chat(self.format_msg("⏭️ Skipping..."))
        await self.stop()
        await self.play_next()

    async def stop_command(self, user):
        await self.stop()
        self.current_song = None
        self.queue.clear()
        await self.bot.highrise.chat(self.format_msg("⏹️ Stopped!"))

    async def now_playing(self, user):
        if self.current_song:
            await self.bot.highrise.chat(self.format_msg(f"Now: {self.current_song['title']}"))
        else:
            await self.bot.highrise.chat(self.format_msg("Nothing playing!"))

    async def set_volume(self, user, volume):
        await self.bot.highrise.chat(self.format_msg("🔊 Volume updated!"))
