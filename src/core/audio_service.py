import time
from pathlib import Path
import logging
import pyglet

from src.shared.config import MUSIC_FILE_PATH
logger = logging.getLogger(__name__)


class AudioService:
    def __init__(self, music_path:Path = MUSIC_FILE_PATH):
        self.music_path:str = music_path.as_posix()

    def resume_music(self):
        # 1. Завантажуємо файл за повним шляхом (використовуємо .load)
        sound_source = pyglet.media.load(self.music_path, streaming=False)

        # 2. Створюємо плеєр (це важливо, інакше Python може прибрати джерело до завершення відтворення)
        self.player = pyglet.media.Player()
        self.player.queue(sound_source)

        logger.info("Play Music")
        self.player.play()