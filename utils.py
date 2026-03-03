import os
import logging
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

class Logger:
    @staticmethod
    def info(msg):
        logging.info(msg)

    @staticmethod
    def error(msg):
        logging.error(msg)

    @staticmethod
    def warning(msg):
        logging.warning(msg)


class Config:
    def __init__(self):
        self.icecast_url = os.getenv("ICECAST_URL", "icecast://source:hackme@localhost:8000/stream")
        self.icecast_user = os.getenv("ICECAST_USER", "source")
        self.icecast_pass = os.getenv("ICECAST_PASS", "hackme")
        self.admins = [a.strip() for a in os.getenv("ADMINS", "").split(",") if a.strip()]
        # Force ffmpeg for Linux environment
        self.ffmpeg_path = "ffmpeg"
        self.youtube_api_key = os.getenv("YOUTUBE_API_KEY", "")
        self.highrise_token = os.getenv("HIGHRISE_TOKEN", "")
        self.room_id = os.getenv("ROOM_ID", "")

    @staticmethod
    def load():
        return Config()
