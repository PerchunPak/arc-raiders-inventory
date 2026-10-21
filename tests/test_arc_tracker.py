import datetime as dt
from pathlib import Path

import pytest
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.models import (
    ArcItemTypeAdapter,
    ArcMaterial,
    ArcQuickUse,
    ArcWeapon,
    BaseArcItem,
    Effect,
    ItemCatalog,
)


@pytest.fixture
def item_data() -> dict[str, object]:
    return {
        "id": "test_item",
        "name": {"en": "Test item", "de": "Testgegenstand"},
        "description": {"en": "A test item."},
        "type": "Quick Use",
        "rarity": "Common",
        "value": 100,
        "weightKg": 0.5,
        "stackSize": 5,
        "imageFilename": "https://example.com/test.png",
        "updatedAt": "03/22/2026",
        "addedIn": "base",
    }


@pytest.mark.parametrize(
    ("item_type", "expected"),
    [
        ("Quick Use", ArcQuickUse),
        ("Basic Material", ArcMaterial),
        ("Topside Material", ArcMaterial),
        ("Refined Material", ArcMaterial),
        ("Recyclable", ArcMaterial),
    ],
)
def test_item_dispatch(
    item_data: dict[str, object], item_type: str, expected: type[BaseArcItem]
) -> None:
    item_data["type"] = item_type
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert isinstance(item, expected)
    assert item.name == "Test item"
    assert item.description == "A test item."
    assert item.updated_at == dt.date(2026, 3, 22)


@pytest.mark.parametrize("craftable", [True, False])
def test_optional_crafting(
    item_data: dict[str, object], *, craftable: bool
) -> None:
    if craftable:
        item_data.update({"craftBench": "workbench", "recipe": {"fabric": 2}})
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert isinstance(item, ArcQuickUse)
    assert item.recipe == ({"fabric": 2} if craftable else None)


@pytest.mark.parametrize(
    "item_type",
    [
        "Assault Rifle",
        "Battle Rifle",
        "Hand Cannon",
        "LMG",
        "Pistol",
        "SMG",
        "Shotgun",
        "Sniper Rifle",
        "Special",
    ],
)
def test_weapon_dispatch(item_data: dict[str, object], item_type: str) -> None:
    item_data.update({"type": item_type, "isWeapon": True})
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert isinstance(item, ArcWeapon)


@pytest.mark.parametrize("date", ["03/22/26", "03/22/2026", "2026-03-22"])
def test_date_formats(item_data: dict[str, object], date: str) -> None:
    item_data.update({"name": "Test item", "updatedAt": date})
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert item.updated_at == dt.date(2026, 3, 22)


def test_effect_preserves_values_and_translations() -> None:
    effect = Effect.model_validate(
        {
            "value": "5/s",
            "en": "Healing",
            "de": "Heilung",
            "texts": {"en": "Restores health."},
        }
    )
    assert effect.value == "5/s"
    assert effect.labels == {"en": "Healing", "de": "Heilung"}
    assert effect.texts == {"en": "Restores health."}
    assert Effect.model_validate_json(effect.model_dump_json()) == effect


INVALID_ITEMS: list[dict[str, object]] = [
    {"type": "Unknown"},
    {"extraField": True},
    {"name": {"de": "Missing English"}},
    {"mechanics": {"classification": {"category": "Gadget"}, "extra": 1}},
    {
        "mechanics": {
            "classification": {"category": "Gadget"},
            "gadget": {"noiseRangeM": "loud"},
        }
    },
    {"recipe": {"fabric": "many"}},
    {"vendors": [{"trader": "Apollo", "cost": {"coins": "many"}}]},
]


@pytest.mark.parametrize("invalid", INVALID_ITEMS)
def test_invalid_item(
    item_data: dict[str, object], invalid: dict[str, object]
) -> None:
    item_data.update(invalid)
    with pytest.raises(ValidationError):
        _ = ArcItemTypeAdapter.validate_python(item_data)


def test_full_catalog() -> None:
    path = Path(__file__).resolve().parents[1] / "items.json"
    if not path.exists():
        pytest.skip("The local items.json dataset is not available.")
    catalog = ItemCatalog.model_validate_json(path.read_bytes())
    assert len(catalog.items) == catalog.item_count
    assert len({item.id for item in catalog.items}) == catalog.item_count
    # Validate normalized model output too, including dates and effects.
    assert ItemCatalog.model_validate_json(catalog.model_dump_json()) == catalog
