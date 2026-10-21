import datetime as dt
import inspect
import logging
import sys

import inject
import typing_extensions as te
from loguru import logger

from arc_raiders_inventory.config import Config
from arc_raiders_inventory.utils import DATA_DIR, INJECTED


@inject.autoparams
def setup_logging(config: Config = INJECTED) -> None:
    logger.remove()
    _ = logger.add(
        sys.stdout,
        level=0,
        filter={
            module: level.value
            for module, level in config.logging.per_module.items()
        },
        colorize=True,
        serialize=config.logging.json,
        backtrace=True,
        diagnose=True,
    )

    logging.basicConfig(handlers=[InterceptHandler()], level=0, force=True)

    today = dt.datetime.now().date()  # ruff: ignore[call-datetime-now-without-tzinfo]
    log_directory = DATA_DIR / "logs" / today.strftime("%Y-%m")
    log_directory.mkdir(parents=True, exist_ok=True)
    _ = logger.add(
        log_directory / f"{today}.log",
        level=0,
        filter={
            module: level.value
            for module, level in config.logging.per_module.items()
        },
        colorize=False,
        serialize=config.logging.json,
        backtrace=True,
        diagnose=True,
    )

    logger.debug("Logging was setup!")


# redirect stdlib logging to loguru
class InterceptHandler(logging.Handler):
    @te.override
    def emit(self, record: logging.LogRecord) -> None:
        # Get corresponding Loguru level if it exists.
        level: str | int
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno

        # Find caller from where originated the logged message.
        frame, depth = inspect.currentframe(), 0
        while frame and (
            depth == 0 or frame.f_code.co_filename == logging.__file__
        ):
            frame = frame.f_back
            depth += 1

        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.msg.replace("%s", "{}"), *(record.args or ())
        )
