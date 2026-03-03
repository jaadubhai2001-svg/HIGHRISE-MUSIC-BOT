import time
import asyncio
import random
from highrise import BaseBot
from highrise.models import ChatEvent
from utils import Logger, Config
from song_queue import SongQueue
from music import MusicPlayer
from icecast import IcecastStreamer
from youtube import YouTubeClient


class MusicBot(BaseBot):
    def __init__(self):
        super().__init__()
        self.config = Config.load()
        self.song_queue = SongQueue()
        self.music_player = MusicPlayer(self.song_queue, self.config, self)
        self.icecast = IcecastStreamer(self.config)
        self.youtube = YouTubeClient(self.config)
        self.cooldowns = {}
        self.admins = set(self.config.admins)

    def format_msg(self, text):
        emojis = ["✨", "🎵", "🌈", "🔥", "💫"]
        return f"{random.choice(emojis)} {text[:110]} {random.choice(emojis)}"

    async def on_start(self, session_metadata) -> None:
        Logger.info(f"Bot connected. Session: {session_metadata.user_id}")
        await self.icecast.connect()

    async def on_chat(self, user, message: str) -> None:
        await self.handle_message(user.username, message)

    async def handle_message(self, user: str, message: str) -> None:
        try:
            if not message.startswith("!"):
                return
            
            now = time.time()
            last = self.cooldowns.get(user, 0)
            if now - last < 1.5:
                return
            self.cooldowns[user] = now
            
            args = message[1:].split()
            if not args:
                return
            cmd = args[0].lower()
            params = args[1:]
            
            admin_cmds = {"stop", "clear", "remove"}
            if cmd in admin_cmds and user not in self.admins:
                await self.highrise.chat(self.format_msg("❌ Admin only command!"))
                return

            if cmd == "play" or cmd == "p":
                if params:
                    await self.music_player.play_command(user, " ".join(params))
                else:
                    await self.highrise.chat(self.format_msg("Usage: !play <song name>"))
            
            elif cmd == "skip" or cmd == "s":
                await self.music_player.skip_command(user)
            
            elif cmd == "stop":
                await self.music_player.stop_command(user)
            
            elif cmd == "now" or cmd == "np" or cmd == "nowplaying":
                await self.music_player.now_playing(user)
            
            elif cmd == "queue" or cmd == "q":
                q_list = self.song_queue.queue
                if not q_list:
                    await self.highrise.chat(self.format_msg("Queue is empty! 🎈"))
                else:
                    text = "Queue: " + ", ".join([s['title'] for s in q_list[:3]])
                    await self.highrise.chat(self.format_msg(text))
            
            elif cmd == "help":
                await self.highrise.chat(self.format_msg("Commands: !play, !skip, !now, !queue, !stop, !loop"))
            
            elif cmd == "loop":
                self.song_queue.toggle_loop(user)
                mode = "ON" if self.song_queue.loop else "OFF"
                await self.highrise.chat(self.format_msg(f"Loop mode is now {mode}!"))
            
            elif cmd == "clear":
                self.song_queue.clear(user)
                await self.highrise.chat(self.format_msg("Queue cleared! 🧹"))

        except Exception as e:
            Logger.error(f"Command error: {e}")
            await self.highrise.chat(self.format_msg("⚠️ Something went wrong!"))
