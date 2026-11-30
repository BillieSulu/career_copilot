import logging

from app.core.config import LOG_LEVEL


def configure_logging():

    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )