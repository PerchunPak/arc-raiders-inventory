import typing as t

import attrs
import httpx2
import inject
from loguru import logger

from arc_raiders_inventory.arc_tracker.models.hideout import HideoutModule
from arc_raiders_inventory.arc_tracker.models.items import AnyArcItem
from arc_raiders_inventory.arc_tracker.models.loadout import (
    AnyLoadoutItem,
    LoadoutDurableItem,
    LoadoutItem,
    LoadoutWeapon,
)
from arc_raiders_inventory.arc_tracker.models.projects import Project
from arc_raiders_inventory.arc_tracker.models.quests import Quest
from arc_raiders_inventory.arc_tracker.models.root import (
    HideoutCatalog,
    ItemCatalog,
    Loadout,
    ProjectCatalog,
    QuestCatalog,
    Stash,
    UserBlueprints,
    UserHideout,
    UserProjects,
    UserQuests,
)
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

    async def get_quests(self) -> dict[str, Quest]:
        logger.info("Fetching all quests...")

        response = await self.client.get(
            f"{BASE_URL}/quests", headers=self.headers
        )
        _ = response.raise_for_status()
        data = response.json()
        catalog = QuestCatalog.model_validate(data)

        logger.info(f"Loaded {len(catalog.quests)} quests")
        return catalog.quests

    async def get_hideouts(self) -> dict[str, HideoutModule]:
        logger.info("Fetching all hideouts...")

        response = await self.client.get(
            f"{BASE_URL}/hideout", headers=self.headers
        )
        _ = response.raise_for_status()
        catalog = HideoutCatalog.model_validate(response.json())

        logger.info(f"Loaded {len(catalog.hideout_modules)} hideout modules")
        return catalog.hideout_modules

    async def get_projects(self) -> dict[str, Project]:
        logger.info("Fetching all projects...")

        response = await self.client.get(
            f"{BASE_URL}/projects", headers=self.headers
        )
        _ = response.raise_for_status()
        catalog = ProjectCatalog.model_validate(response.json())

        logger.info(f"Loaded {len(catalog.projects)} projects")
        return catalog.projects

    async def get_loadout(self, all_items: dict[str, AnyArcItem]) -> Loadout:
        logger.info("Fetching loadout...")

        response = await self.client.get(
            f"{BASE_URL}/v2/user/loadout", headers=self.headers
        )
        _ = response.raise_for_status()
        data = response.json()["data"]
        equipment = data["loadout"]

        for slot in ("augment", "shield", "weapon1", "weapon2"):
            if equipment[slot] is not None:
                equipment[slot] = self._parse_loadout_item(
                    all_items, equipment[slot]
                )
        for slot in (
            "backpack",
            "quickItems",
            "safePocket",
            "augmentedSlots",
            "other",
        ):
            equipment[slot] = [
                self._parse_loadout_item(all_items, item)
                for item in equipment[slot]
            ]

        result = Loadout.model_validate(data)
        logger.info("Loaded loadout")
        return result

    def _parse_loadout_item(
        self, all_items: dict[str, AnyArcItem], item: dict[str, t.Any]
    ) -> AnyLoadoutItem:
        item = item.copy()
        item["item"] = all_items[item.pop("itemId")]

        if "attachments" in item:
            item["attachments"] = [
                all_items[attachment["itemId"]]
                for attachment in item["attachments"]
            ]
            return LoadoutWeapon.model_validate(item)
        if "durabilityPercent" in item:
            return LoadoutDurableItem.model_validate(item)
        return LoadoutItem.model_validate(item)

    async def get_user_quests(self) -> UserQuests:
        logger.info("Fetching user's quests...")

        response = await self.client.get(
            f"{BASE_URL}/v2/user/quests", headers=self.headers
        )
        _ = response.raise_for_status()
        result = UserQuests.model_validate(response.json()["data"])

        logger.info(f"Loaded {len(result.quests)} user quests")
        return result

    async def get_user_hideout(self) -> UserHideout:
        logger.info("Fetching user's hideout...")

        response = await self.client.get(
            f"{BASE_URL}/v2/user/hideout", headers=self.headers
        )
        _ = response.raise_for_status()
        result = UserHideout.model_validate(response.json()["data"])

        logger.info(f"Loaded {len(result.modules)} user hideout modules")
        return result

    async def get_user_projects(self) -> UserProjects:
        logger.info("Fetching user's projects...")

        response = await self.client.get(
            f"{BASE_URL}/v2/user/projects", headers=self.headers
        )
        _ = response.raise_for_status()
        result = UserProjects.model_validate(response.json()["data"])

        logger.info(f"Loaded {len(result.projects)} user projects")
        return result

    async def get_user_blueprints(self) -> UserBlueprints:
        logger.info("Fetching user's blueprints...")

        response = await self.client.get(
            f"{BASE_URL}/v2/user/blueprints", headers=self.headers
        )
        _ = response.raise_for_status()
        result = UserBlueprints.model_validate(response.json()["data"])

        logger.info(f"Loaded {len(result.blueprints)} user blueprints")
        return result

    async def get_stash(self, all_items: dict[str, AnyArcItem]) -> Stash:
        logger.info("Fetching stash...")

        items: list[StashItem] = []
        categories: dict[str, StashCategory] = {}
        overflow: list[StashItem] = []

        page = 0
        total_pages = 10000
        data: dict[str, t.Any] = {}
        while page < total_pages:
            page += 1
            logger.debug(f"Fetching page {page}...")

            response = await self.client.get(
                f"{BASE_URL}/v2/user/stash",
                headers=self.headers,
                params={
                    "page": page,
                    "per_page": 500,
                },
            )
            _ = response.raise_for_status()
            data = response.json()["data"]

            total_pages = data["pagination"]["totalPages"]

            current_categories: dict[int, StashCategory] = {}
            for category in data["categories"]:
                id = t.cast("int", category.pop("category"))
                parsed = StashCategory.model_validate(category)

                current_categories[id] = parsed

                if parsed.key in categories:
                    assert categories[parsed.key] == parsed
                categories[parsed.key] = parsed

            items.extend(
                self._parse_stash_item(all_items, current_categories, item)
                for item in data["items"]
            )
            # I don't actually have anything in overflow, so let's hope it works
            overflow.extend(
                self._parse_stash_item(all_items, current_categories, item)
                for item in data["overflow"]
            )

        logger.success(
            f"Fetched {len(items) + len(overflow)} items and {len(categories)} "
            "categories from stash"
        )

        data["items"] = items
        data["overflow"] = overflow
        data["categories"] = list(categories.values())
        _ = data.pop("pagination")
        return Stash.model_validate(data)

    def _parse_stash_item(
        self,
        all_items: dict[str, AnyArcItem],
        current_categories: dict[int, StashCategory],
        item: dict[str, t.Any],
    ) -> StashItem:
        item = item.copy()
        item["category"] = current_categories[item["category"]]
        item["item"] = all_items[item.pop("itemId")]

        if "attachments" in item:
            item["attachments"] = [
                all_items[attachment["itemId"]]
                for attachment in item["attachments"]
            ]
            return StashWeapon.model_validate(item)
        if "durabilityPercent" in item:
            return StashDurableItem.model_validate(item)
        return StashItem.model_validate(item)
