"""One logging format for console and file. Never log secrets."""
import logging

from src.utils.helpers import load_config, resolve

_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter(_FORMAT, "%H:%M:%S"))
    logger.addHandler(console)
    log_dir = resolve(load_config()["paths"]["logs"])
    log_dir.mkdir(exist_ok=True)
    file = logging.FileHandler(log_dir / "fleetassist.log", encoding="utf-8")
    file.setFormatter(logging.Formatter(_FORMAT))
    logger.addHandler(file)
    logger.propagate = False
    return logger
