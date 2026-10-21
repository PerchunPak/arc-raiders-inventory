import collections.abc as c

import httpx2
import pytest

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI


@pytest.fixture
async def arc_tracker_api() -> c.AsyncGenerator[ArcTrackerAPI]:
    async with httpx2.AsyncClient() as client:
        yield ArcTrackerAPI(
            client=client,
            headers={
                "X-App-Key": "test-app",
                "Authorization": "Bearer test-user",
            },
        )
