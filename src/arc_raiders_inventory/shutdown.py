import collections.abc as c
import contextlib

import httpx2
import inject


@contextlib.asynccontextmanager
async def shutdown_hook() -> c.AsyncGenerator[None]:
    try:
        yield
    finally:
        try:
            client = inject.instance(httpx2.AsyncClient)
        except inject.InjectorException:
            pass
        else:
            await client.__aexit__()
