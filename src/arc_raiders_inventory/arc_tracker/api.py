import typing as t

import attrs
import httpx2
import inject
from loguru import logger

from arc_raiders_inventory.arc_tracker.models.items import AnyArcItem
from arc_raiders_inventory.arc_tracker.models.root import ItemCatalog, Stash
from arc_raiders_inventory.arc_tracker.models.stash import (
    StashCategory,
    StashDurableItem,
    StashItem,
    StashWeapon,
)
from arc_raiders_inventory.config import Config
from arc_raiders_inventory.utils import INJECTED

BASE_URL = "https://arctracker.io/api"


# https://arctracker.io/developers/docs
@attrs.define
class ArcTrackerAPI:
    client: httpx2.AsyncClient
    headers: dict[str, str]

    @classmethod
    @inject.autoparams
    def init(
        cls,
        config: Config = INJECTED,
        client: httpx2.AsyncClient = INJECTED,
    ) -> t.Self:
        return cls(
            client=client,
            headers={
                "X-App-Key": config.arc_tracker.app_token,
                "Authorization": f"Bearer {config.arc_tracker.user_token}",
            },
        )

    async def get_items(self) -> dict[str, AnyArcItem]:
        logger.info("Loading ARC items...")

        response = await self.client.get(
            f"{BASE_URL}/items", headers=self.headers
        )
        _ = response.raise_for_status()
        data = response.json()
        catalog = ItemCatalog.model_validate(data)

        result = {item.id: item for item in catalog.items}
        logger.info(f"Loaded {len(result)} ARC items")
        return result
