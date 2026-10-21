import sys
import typing as t
from pathlib import Path

import cyclopts
import inject
from loguru import logger

from arc_raiders_inventory.config import Config
from arc_raiders_inventory.injections import inject_configure
from arc_raiders_inventory.logging import setup_logging

app = cyclopts.App(name="arc-raiders-inventory", version_flags=[])
app.meta.group_parameters = cyclopts.Group("Session Parameters", sort_key=0)

_CWD = Path.cwd()


@app.meta.default
def callback(
    *tokens: t.Annotated[
        str, cyclopts.Parameter(show=False, allow_leading_hyphen=True)
    ],
) -> None:
    config = Config.setup()

    _ = inject.configure(
        inject_configure(config=config),
        bind_in_runtime=False,
        allow_override=True,
    )
    setup_logging()

    app(tokens)


@app.command()
async def client() -> None:
    pass


def start() -> None:
    with logger.catch(onerror=lambda _: sys.exit(1)):
        app.meta()


if __name__ == "__main__":
    start()
