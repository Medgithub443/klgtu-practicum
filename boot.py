import os
import sys

import config
from utils import logger


def run():
    os.makedirs(config.LOGS_DIR, exist_ok=True)
    os.makedirs(config.OUTPUT_DIR, exist_ok=True)
    os.makedirs(config.DATA_DIR, exist_ok=True)

    logger.info("boot: директории готовы")
    logger.info(f"boot: SEED = {config.SEED}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as _  # noqa
        logger.info("boot: matplotlib OK (Agg backend)")
    except ImportError:
        logger.warn("boot: matplotlib не установлен — графики будут недоступны")

    try:
        import sklearn  # noqa
        logger.info("boot: sklearn OK")
    except ImportError:
        logger.warn("boot: sklearn не установлен — ML будет недоступен")
