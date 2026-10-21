import collections.abc as c
import contextlib

import httpx2
import inject


@contextlib.asynccontextmanager
async def shutdown_hook() -> c.AsyncGenerator[None]:
    try:
        yield
    finally:
        client = inject.instance(httpx2.AsyncClient)
        await client.__aexit__()
