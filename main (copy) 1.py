import asyncio
import os
import shutil  # Add this to help find FFmpeg
from dotenv import load_dotenv
from utils import Logger

load_dotenv()

# --- AUTO-DETECT FFMPEG ---
# This looks for 'ffmpeg' in the system path.
# On Replit, it will find the Linux version automatically.
DETECTED_FFMPEG = shutil.which("ffmpeg")
if DETECTED_FFMPEG:
    os.environ["FFMPEG_PATH"] = DETECTED_FFMPEG
    Logger.info(f"FFmpeg detected at: {DETECTED_FFMPEG}")
else:
    Logger.warning("FFmpeg not found in system path. Music might not play.")
# --------------------------

ROOM_ID = os.getenv("ROOM_ID", "")
HIGHRISE_TOKEN = os.getenv("HIGHRISE_TOKEN", "")


async def main():
    Logger.info("Starting Highrise Music Bot...")
    if not ROOM_ID or not HIGHRISE_TOKEN:
        Logger.error(
            "ROOM_ID and HIGHRISE_TOKEN must be set in environment variables.")
        return

    from highrise.__main__ import main as sdk_main, BotDefinition
    from commands import MusicBot

    bot = MusicBot()
    # Ensure definitions are correctly mapped
    definitions = [
        BotDefinition(bot=bot, room_id=ROOM_ID, api_token=HIGHRISE_TOKEN)
    ]
    await sdk_main(definitions)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        Logger.info("Bot shutdown requested.")
