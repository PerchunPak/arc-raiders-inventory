import typing as t

import inject

from arc_raiders_inventory.config import Config


def inject_configure(
    config: Config,
) -> t.Callable[[inject.Binder], None]:
    def wrapped(binder: inject.Binder) -> None:
        _ = binder.bind(Config, config)

    return wrapped
