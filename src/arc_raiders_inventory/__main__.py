import asyncio
import sys
import typing as t
from pathlib import Path

import cyclopts
import httpx2
import inject
from loguru import logger

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI
from arc_raiders_inventory.config import Config
from arc_raiders_inventory.injections import inject_configure
from arc_raiders_inventory.logging import setup_logging
from arc_raiders_inventory.shutdown import shutdown_hook

app = cyclopts.App(name="arc-raiders-inventory", version_flags=[])
app.meta.group_parameters = cyclopts.Group("Session Parameters", sort_key=0)

_CWD = Path.cwd()


@app.meta.default
async def callback(
    *tokens: t.Annotated[
        str, cyclopts.Parameter(show=False, allow_leading_hyphen=True)
    ],
) -> None:
    config = Config.setup()
    http_client = await httpx2.AsyncClient().__aenter__()  # ruff: ignore[unnecessary-dunder-call]

    _ = inject.configure(
        inject_configure(
            config=config,
            http_client=http_client,
        ),
        bind_in_runtime=False,
        allow_override=True,
    )
    setup_logging()

    await app.run_async(tokens)


@app.default()
async def default_command() -> None:
    api = ArcTrackerAPI.init()
    items = await api.get_items()
    _stash = await api.get_stash(items)
    _quests = await api.get_quests()
    _hideouts = await api.get_hideouts()
    _projects = await api.get_projects()
    _loadout = await api.get_loadout(items)
    _user_quests = await api.get_user_quests()
    _user_hideout = await api.get_user_hideout()
    _user_projects = await api.get_user_projects()
    _user_blueprints = await api.get_user_blueprints()


async def _start() -> None:
    with logger.catch(onerror=lambda _: sys.exit(1)):
        async with shutdown_hook():
            await app.meta.run_async()


def start() -> None:
    asyncio.run(_start())


if __name__ == "__main__":
    start()
