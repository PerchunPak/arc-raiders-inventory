import collections.abc as c
import datetime as dt
import typing as t
from unittest.mock import MagicMock

import httpx2
import pytest
import respx

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.items import (
    ArcModification,
    ArcWeapon,
)
from arc_raiders_inventory.arc_tracker.models.root import Stash
from arc_raiders_inventory.arc_tracker.models.stash import (
    StashCategory,
    StashCurrencies,
    StashDurableItem,
    StashItem,
    StashSlots,
    StashWeapon,
)

HULLCRACKER: dict[str, t.Any] = {
    "itemId": "hullcracker_iii",
    "name": "Hullcracker III",
    "quantity": 1,
    "slotIndex": 15,
    "category": 1,
    "durabilityPercent": 65,
    "attachments": [
        {"itemId": "angled_grip_i", "name": "Angled Grip I"},
        {"itemId": "padded_stock", "name": "Padded Stock"},
    ],
}
HULLCRACKER_PARSED = ArcWeapon(
    id="hullcracker_iii",
    name="Hullcracker III",
    description="A pump-action grenade launcher whose projectiles only",
    type="Special",
    rarity="Epic",
    stack_size=1,
    image_filename="https://cdn.arctracker.io/items/v2/hullcracker_iii.png",
    updated_at=dt.date(2026, 3, 17),
    added_in="base",
    is_weapon=True,
)
ANGLED_GRIP = ArcModification(
    id="angled_grip_i",
    name="Angled Grip I",
    description="Slightly reduces horizontal recoil.",
    type="Modification",
    rarity="Common",
    stack_size=1,
    image_filename="https://cdn.arctracker.io/items/v2/angled_grip_i.png",
    updated_at=dt.date(2026, 3, 22),
    added_in="base",
    compatible_with=["Hullcracker"],
)
PADDED_STOCK = ArcModification(
    id="padded_stock",
    name="Padded Stock",
    description="Significantly improves stability.",
    rarity="Epic",
    stack_size=1,
    image_filename="https://cdn.arctracker.io/items/v2/padded_stock.png",
    updated_at=dt.date(2026, 3, 22),
    added_in="base",
    type="Modification",
    compatible_with=["Hullcracker"],
)


@pytest.fixture
async def arc_tracker_api() -> c.AsyncGenerator[ArcTrackerAPI]:
    config = MagicMock()
    config.arc_tracker.app_token = "arc_aa_foo"  # ruff: ignore[hardcoded-password-string]
    config.arc_tracker.user_token = "arc_bb_bar"  # ruff: ignore[hardcoded-password-string]

    async with httpx2.AsyncClient() as client:
        yield ArcTrackerAPI.init(config=config, client=client)


async def test_get_stash(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    no_durability_no_attachments = HULLCRACKER.copy()
    _ = no_durability_no_attachments.pop("durabilityPercent")
    _ = no_durability_no_attachments.pop("attachments")
    no_durability = HULLCRACKER.copy()
    _ = no_durability.pop("durabilityPercent")
    no_attachments = HULLCRACKER.copy()
    _ = no_attachments.pop("attachments")

    base_request: dict[str, t.Any] = {
        "currencies": {
            "credits": 100,
            "cred": 123,
            "raiderTokens": 333,
            "xp": 123456,
        },
        "slots": {"used": 231, "max": 232},
        "pagination": {
            "page": 1,
            "perPage": 1,
            "total": 4,
            "totalPages": 4,
        },
        "syncedAt": "2026-10-21T10:03:32.658Z",
        "value": 840016,
        "categories": [
            {
                "category": 1,
                "key": "augments",
                "stacks": 5,
                "value": 10140,
                "observedAt": "2026-10-21T10:03:32.658Z",
                "changedAt": "2026-10-21T10:03:32.658Z",
                "source": "category",
            },
        ],
        "overflow": [no_durability_no_attachments],
        "source": "app",
    }

    route = httpx2_mock.get(f"{BASE_URL}/v2/user/stash")
    route.side_effect = [
        respx.MockResponse(json={"data": {"items": [item], **base_request}})
        for item in [
            no_durability_no_attachments,
            no_durability,
            no_attachments,
            HULLCRACKER,
        ]
    ]

    result = await arc_tracker_api.get_stash(
        {
            "hullcracker_iii": HULLCRACKER_PARSED,
            "angled_grip_i": ANGLED_GRIP,
            "padded_stock": PADDED_STOCK,
        }
    )

    stash_category = StashCategory(
        key="augments",
        stacks=5,
        value=10140,
        observed_at=dt.datetime.fromisoformat("2026-10-21T10:03:32.658Z"),
        changed_at=dt.datetime.fromisoformat("2026-10-21T10:03:32.658Z"),
        source="category",
    )
    hullcracker_in_stash: dict[str, t.Any] = {
        "item": HULLCRACKER_PARSED,
        "name": "Hullcracker III",
        "quantity": 1,
        "slot_index": 15,
        "category": stash_category,
    }
    assert result == Stash(
        items=[
            StashItem(**hullcracker_in_stash),
            StashWeapon(
                **hullcracker_in_stash, attachments=[ANGLED_GRIP, PADDED_STOCK]
            ),
            StashDurableItem(**hullcracker_in_stash, durability_percent=65),
            StashWeapon(
                **hullcracker_in_stash,
                durability_percent=65,
                attachments=[ANGLED_GRIP, PADDED_STOCK],
            ),
        ],
        currencies=StashCurrencies(
            credits=100,
            cred=123,
            raider_tokens=333,
            xp=123456,
        ),
        slots=StashSlots(used=231, max=232),
        synced_at=dt.datetime.fromisoformat("2026-10-21T10:03:32.658Z"),
        value=840016,
        categories=[stash_category],
        overflow=[StashItem(**hullcracker_in_stash) for _ in range(4)],
        source="app",
    )

    assert len(route.calls) == 4
    assert (
        route.calls[0].request.url  # pyright: ignore[reportUnknownMemberType]
        == "https://arctracker.io/api/v2/user/stash?page=1&per_page=500"
    )
    assert (
        route.calls[1].request.url  # pyright: ignore[reportUnknownMemberType]
        == "https://arctracker.io/api/v2/user/stash?page=2&per_page=500"
    )
    assert (
        route.calls[2].request.url  # pyright: ignore[reportUnknownMemberType]
        == "https://arctracker.io/api/v2/user/stash?page=3&per_page=500"
    )
    assert (
        route.calls[3].request.url  # pyright: ignore[reportUnknownMemberType]
        == "https://arctracker.io/api/v2/user/stash?page=4&per_page=500"
    )


async def test_get_stash_invalid_category(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    route = httpx2_mock.get(f"{BASE_URL}/v2/user/stash").respond(
        json={
            "data": {
                "pagination": {"totalPages": 2},
                "categories": [
                    {
                        "category": 1,
                        "key": "augments",
                        "stacks": 5,
                        "value": 10140,
                        "observedAt": "2026-10-21T10:03:32.658Z",
                        "changedAt": "2026-10-21T10:03:32.658Z",
                        "source": "category",
                    },
                    {
                        "category": 1,
                        "key": "augments",
                        "stacks": 10,
                        "value": 10166,
                        "observedAt": "2026-10-21T10:03:32.658Z",
                        "changedAt": "2026-10-21T10:03:32.658Z",
                        "source": "category",
                    },
                ],
            }
        }
    )

    with pytest.raises(AssertionError):
        _ = await arc_tracker_api.get_stash({})

    assert len(route.calls) == 1
    assert (
        route.calls[0].request.url  # pyright: ignore[reportUnknownMemberType]
        == "https://arctracker.io/api/v2/user/stash?page=1&per_page=500"
    )
