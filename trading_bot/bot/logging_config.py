import logging
from logging.handlers import RotatingFileHandler


def setup_logger(log_file: str = "trading_bot.log") -> None:
    """Configure root logger for file + console output."""
    logger = logging.getLogger()

    # Avoid duplicate handlers when main() is called multiple times in tests.
    if logger.handlers:
        return

    logger.setLevel(logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler = RotatingFileHandler(log_file, maxBytes=1_000_000, backupCount=3)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
