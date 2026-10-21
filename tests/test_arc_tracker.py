import datetime as dt
from pathlib import Path

import pytest
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.mechanics import (
    MechanicsAugmentIntegrated,
    MechanicsCard,
    MechanicsDeployable,
    MechanicsGadget,
    MechanicsModModifiers,
    MechanicsModOps,
    MechanicsShield,
    MechanicsThrowable,
    MechanicsUse,
    MechanicsWeaponBase,
    MechanicsWeaponBaseRangeByDispersion,
    MechanicsWeaponFiring,
    MechanicsWeaponFiringPenetration,
    MechanicsWeaponOnHit,
)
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


@pytest.mark.parametrize(
    ("date", "expected"),
    [
        ("03/22/26", dt.date(2026, 3, 22)),
        ("03/22/2026", dt.date(2026, 3, 22)),
        ("2026-03-22", dt.date(2026, 3, 22)),
        ("3/2/2026", dt.date(2026, 3, 2)),
        ("3/22/26", dt.date(2026, 3, 22)),
        ("3/2/26", dt.date(2026, 3, 2)),
        ("03/2/2026", dt.date(2026, 3, 2)),
        ("03/2/26", dt.date(2026, 3, 2)),
    ],
)
def test_date_formats(
    item_data: dict[str, object], date: str, expected: dt.date
) -> None:
    item_data.update({"name": "Test item", "updatedAt": date})
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert item.updated_at == expected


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
    {"updatedAt": "3/32/2026"},
    {"updatedAt": "3/2/2"},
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
    path = Path(__file__).resolve().parents[1] / "data" / "items.json"
    if not path.exists():
        pytest.skip("The local items.json dataset is not available.")
    catalog = ItemCatalog.model_validate_json(path.read_bytes())
    assert len(catalog.items) == catalog.item_count
    assert len({item.id for item in catalog.items}) == catalog.item_count
    # Validate normalized model output too, including dates and effects.
    assert ItemCatalog.model_validate_json(catalog.model_dump_json()) == catalog


@pytest.mark.parametrize("bench", ["new_bench", ["new_bench", "workbench"]])
def test_new_crafting_and_trader_identifiers(
    item_data: dict[str, object], bench: str | list[str]
) -> None:
    changes: dict[str, object] = {
        "craftBench": bench,
        "craftSkills": {"new_bench": ["new_skill"]},
        "vendors": [{"trader": "Ermal", "cost": {"coins": 10}}],
    }
    item_data.update(changes)
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert isinstance(item, ArcQuickUse)
    assert item.craft_bench == bench
    assert item.craft_skills == {"new_bench": ["new_skill"]}
    assert item.vendors[0].trader == "Ermal"


def test_new_upgrade_station(item_data: dict[str, object]) -> None:
    changes: dict[str, object] = {
        "type": "Pistol",
        "isWeapon": True,
        "upgrades": [
            {
                "to": "upgraded_pistol",
                "cost": {"metal_parts": 2},
                "requires": [{"station": "new_bench", "level": 1}],
            }
        ],
    }
    item_data.update(changes)
    item = ArcItemTypeAdapter.validate_python(item_data)
    assert isinstance(item, ArcWeapon)
    assert item.upgrades[0].requires[0].model_dump() == {
        "station": "new_bench",
        "level": 1,
    }


FRACTIONAL_MECHANICS: list[tuple[type[ArcTrackerModel], dict[str, object]]] = [
    (
        MechanicsWeaponBase,
        {
            "fire_power": 12.5,
            "fire_rate": 12.5,
            "bullet_radius": 0.5,
            "non_arc_impact_damage": 12.5,
            "physical_damage": 12.5,
            "clip_size": 10,
            "reload_time_sec": 1.5,
            "multi_shot_pattern": {"grow": 0.5, "minSize": 0.5, "move": 0.5},
        },
    ),
    (
        MechanicsWeaponBaseRangeByDispersion,
        {
            "from_default": [],
            "high_dispersion": 12.5,
            "high_range_m": 12.5,
            "low_dispersion": 0.5,
            "low_range_m": 12.5,
        },
    ),
    (
        MechanicsWeaponFiringPenetration,
        {
            "depth_m": 12.5,
            "max_hits": 6,
            "per_hit_multiplier": 0.75,
        },
    ),
    (MechanicsWeaponFiring, {"kind": "beam", "first_shot_delay_sec": 0.5}),
    (
        MechanicsWeaponOnHit,
        {
            "damage_per_tick": 0.5,
            "damage_type": "thermal",
            "duration_refresh": "onApplication",
            "duration_sec": 1.5,
            "effect": "burn",
            "ignores_hit_multipliers": True,
            "period_reset": "never",
            "period_sec": 0.5,
            "stack_limit": 1,
            "stacking": "byTarget",
            "tick_on_apply": False,
        },
    ),
    (
        MechanicsAugmentIntegrated,
        {
            "asset": "test",
            "cooldown_sec": 12.5,
            "description": {"en": "Test"},
            "initial_amount": 1,
            "max_amount": 1,
            "name": {"en": "Test"},
        },
    ),
    (
        MechanicsModModifiers,
        {
            "amount": 12.5,
            "benefit": "positive",
            "direction": "down",
            "stat": "horizontalRecoil",
            "unit": "percent",
        },
    ),
    (MechanicsModOps, {"stat": "damage", "add": 12.5}),
    (
        MechanicsGadget,
        {
            "activation_cost": 0.5,
            "continuous_cost": 0.5,
            "noise_range_m": 12.5,
        },
    ),
    (
        MechanicsUse,
        {
            "downed_stabilize_sec": 0.5,
            "effect_seconds": 0.5,
            "healing": 12.5,
            "healing_over_seconds": 0.5,
            "shield_recharge": 12.5,
            "shield_recharge_per_second": 0.5,
            "use_time_sec": 0.5,
        },
    ),
    (
        MechanicsCard,
        {
            "arc_stun_sec": 0.5,
            "damage": 12.5,
            "damage_over_time": 0.5,
            "heal_capacity": 12.5,
            "health": 12.5,
            "homing_range_m": 12.5,
            "illumination_radius_m": 12.5,
            "range_m": 12.5,
            "safe_fall_height_m": 12.5,
            "shield_recharge_over_time": 0.5,
            "stamina_drain": 0.5,
            "stamina_regen": 0.5,
            "timer_sec": 0.5,
            "trigger_radius_m": 12.5,
        },
    ),
    (
        MechanicsDeployable,
        {
            "arming_time_sec": 0.5,
            "charge_timer_sec": 0.5,
            "deploy_range_m": 12.5,
            "detection_range_m": 12.5,
            "max_health": 12.5,
        },
    ),
    (
        MechanicsThrowable,
        {
            "detonation_delay_sec": 0.5,
            "ignition_delay_sec": 0.5,
            "max_health": 12.5,
            "tag_range_m": 12.5,
        },
    ),
    (
        MechanicsShield,
        {
            "charge": 12.5,
            "charge_per_plate": 12.5,
            "damage_reduction_percent": 12.5,
            "movement_speed_percent": -12.5,
            "plates": 1,
        },
    ),
]


@pytest.mark.parametrize(("model", "payload"), FRACTIONAL_MECHANICS)
def test_fractional_mechanics(
    model: type[ArcTrackerModel], payload: dict[str, object]
) -> None:
    parsed = model.model_validate(payload)
    for key, value in payload.items():
        if isinstance(value, float):
            assert getattr(parsed, key) == value
