import logging


def logger_basic_config():
    logger = logging.getLogger()       # root logger
    logger.setLevel(logging.INFO)

    # Якщо хендлери вже є — basicConfig не спрацює → додаємо вручну
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            "%Y-%m-%d %H:%M:%S"
        ))
        logger.addHandler(handler)