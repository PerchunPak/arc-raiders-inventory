import typing as t

import httpx2
import inject

from arc_raiders_inventory.config import Config


def inject_configure(
    config: Config,
    http_client: httpx2.AsyncClient,
) -> t.Callable[[inject.Binder], None]:
    def wrapped(binder: inject.Binder) -> None:
        _ = binder.bind(Config, config)
        _ = binder.bind(httpx2.AsyncClient, http_client)

    return wrapped
