import typing as t

import attrs
import httpx2
import inject

from arc_raiders_inventory.arc_tracker.models import AnyArcItem, ItemCatalog
from arc_raiders_inventory.config import Config
from arc_raiders_inventory.utils import INJECTED

BASE_URL = "https://arctracker.io"


# https://arctracker.io/developers/docs
@attrs.define
class ArcTrackerAPI:
    token: str
    client: httpx2.AsyncClient

    @classmethod
    @inject.autoparams
    def init(
        cls,
        config: Config = INJECTED,
        client: httpx2.AsyncClient = INJECTED,
    ) -> t.Self:
        return cls(
            token=config.arc_tracker_token,
            client=client,
        )

    async def get_items(self) -> dict[str, AnyArcItem]:
        response = await self.client.get(f"{BASE_URL}/api/items")
        data = response.json()
        catalog = ItemCatalog.model_validate(data)

        return {item.id: item for item in catalog.items}
