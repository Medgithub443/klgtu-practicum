import logging
import os
import sys
from datetime import datetime

import config


_logger = None


def get_logger():
    global _logger
    if _logger is not None:
        return _logger

    os.makedirs(config.LOGS_DIR, exist_ok=True)

    _logger = logging.getLogger("practicum")
    _logger.setLevel(logging.DEBUG)
    _logger.handlers.clear()

    fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    sh = logging.StreamHandler(sys.stdout)
    sh.setLevel(logging.INFO)
    sh.setFormatter(fmt)
    _logger.addHandler(sh)

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    fh = logging.FileHandler(
        os.path.join(config.LOGS_DIR, f"{config.LOG_FILE}"),
        encoding="utf-8",
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    _logger.addHandler(fh)

    return _logger


def info(msg):
    get_logger().info(msg)


def warn(msg):
    get_logger().warning(msg)


def error(msg):
    get_logger().error(msg)


def debug(msg):
    get_logger().debug(msg)
