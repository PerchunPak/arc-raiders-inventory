import datetime as dt

import httpx2
import pytest
import respx

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.items import (
    AnyArcItem,
    ArcModification,
    ArcQuickUse,
    ArcWeapon,
)
from arc_raiders_inventory.arc_tracker.models.loadout import (
    LoadoutDurableItem,
    LoadoutItem,
    LoadoutWeapon,
)
from arc_raiders_inventory.arc_tracker.models.root import Loadout

HULLCRACKER_PARSED = ArcWeapon(
    id="hullcracker_iii",
    name="Hullcracker III",
    type="Special",
    rarity="Epic",
    stack_size=1,
    image_filename="https://example.com/weapon.png",
    updated_at=dt.date(2026, 10, 7),
    added_in="base",
    is_weapon=True,
)
ANGLED_GRIP = ArcModification(
    id="angled_grip_i",
    name="Angled Grip I",
    type="Modification",
    rarity="Common",
    stack_size=1,
    image_filename="https://example.com/attachment.png",
    updated_at=dt.date(2026, 10, 7),
    added_in="base",
    compatible_with=["Hullcracker"],
)


@pytest.mark.parametrize("durability", [None, 65])
async def test_get_loadout(
    arc_tracker_api: ArcTrackerAPI,
    httpx2_mock: respx.Router,
    durability: int | None,
) -> None:
    bandage = ArcQuickUse(
        id="bandage",
        name="Bandage",
        type="Quick Use",
        rarity="Common",
        stack_size=5,
        image_filename="https://example.com/bandage.png",
        updated_at=dt.date(2026, 10, 7),
        added_in="base",
    )
    all_items: dict[str, AnyArcItem] = {
        bandage.id: bandage,
        HULLCRACKER_PARSED.id: HULLCRACKER_PARSED,
        ANGLED_GRIP.id: ANGLED_GRIP,
    }
    weapon: dict[str, object] = {
        "itemId": HULLCRACKER_PARSED.id,
        "name": HULLCRACKER_PARSED.name,
        "quantity": 1,
        "slotIndex": 0,
        "attachments": [{"itemId": ANGLED_GRIP.id, "name": ANGLED_GRIP.name}],
    }
    if durability is not None:
        weapon["durabilityPercent"] = durability
    consumable: dict[str, object] = {
        "itemId": bandage.id,
        "name": bandage.name,
        "quantity": 5,
        "slotIndex": 0,
    }
    durable: dict[str, object] = {**consumable, "durabilityPercent": 90}
    route = httpx2_mock.get(
        f"{BASE_URL}/v2/user/loadout", headers=arc_tracker_api.headers
    ).respond(
        json={
            "data": {
                "loadout": {
                    "augment": None,
                    "shield": durable,
                    "weapon1": weapon,
                    "weapon2": None,
                    "backpack": [consumable, durable],
                    "quickItems": [consumable],
                    "safePocket": [consumable],
                    "augmentedSlots": [consumable],
                    "other": [weapon],
                    "slotCounts": {
                        "backpack": 2,
                        "quickItems": 1,
                        "safePocket": 1,
                        "augmentedSlots": 1,
                    },
                },
                "syncedAt": "2026-10-21T10:03:32Z",
                "changedAt": "2026-10-21T10:03:32Z",
                "value": 1000,
                "source": "app",
            }
        }
    )

    result = await arc_tracker_api.get_loadout(all_items)

    assert result.synced_at == dt.datetime(
        2026, 10, 21, 10, 3, 32, tzinfo=dt.UTC
    )
    equipment = result.loadout
    assert equipment.augment is None
    assert equipment.weapon2 is None
    assert isinstance(equipment.weapon1, LoadoutWeapon)
    assert equipment.weapon1.item == HULLCRACKER_PARSED
    assert equipment.weapon1.attachments == [ANGLED_GRIP]
    assert equipment.weapon1.durability_percent == durability
    assert isinstance(equipment.shield, LoadoutDurableItem)
    assert equipment.shield.durability_percent == 90
    assert isinstance(equipment.backpack[0], LoadoutItem)
    assert equipment.backpack[0].item == bandage
    assert isinstance(equipment.backpack[1], LoadoutDurableItem)
    for items in [
        equipment.quick_items,
        equipment.safe_pocket,
        equipment.augmented_slots,
    ]:
        assert items[0].item == bandage
    assert isinstance(equipment.other[0], LoadoutWeapon)
    assert equipment.slot_counts.backpack == 2
    assert len(route.calls) == 1
    assert Loadout.model_validate_json(result.model_dump_json()) == result


async def test_get_loadout_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/v2/user/loadout").respond(status_code=404)
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_loadout({})
