from __future__ import annotations

import datetime as dt
import typing as t

from pydantic import BeforeValidator, Field, TypeAdapter, model_validator

from arc_raiders_inventory.arc_tracker.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.mechanics import Mechanics  # ruff: ignore[typing-only-first-party-import]

RarityType: t.TypeAlias = t.Literal[
    "Common", "Uncommon", "Rare", "Epic", "Legendary"
]
CraftBench: t.TypeAlias = t.Literal[
    "equipment_bench",
    "explosives_bench",
    "in_raid",
    "med_station",
    "refiner",
    "utility_bench",
    "weapon_bench",
    "workbench",
]


def _english_text(value: object) -> object:
    if isinstance(value, dict):
        return TypeAdapter(dict[str, str]).validate_python(value).get("en")
    return value


def _item_date(value: object) -> object:
    if isinstance(value, str) and "/" in value:
        date_format = "%m/%d/%y" if len(value) == 8 else "%m/%d/%Y"
        return dt.datetime.strptime(value, date_format).date()  # ruff: ignore[call-datetime-strptime-without-zone]
    return value


EnglishText: t.TypeAlias = t.Annotated[str, BeforeValidator(_english_text)]
ItemDate: t.TypeAlias = t.Annotated[dt.date, BeforeValidator(_item_date)]


class VendorTrade(ArcTrackerModel, frozen=True):
    trader: t.Literal["Apollo", "Celeste", "Tian Wen", "Lance", "Shani"]
    quantity: int = 1
    cost: dict[str, int]
    required_level: int = 0
    limit: int | None = None
    refresh_seconds: int | None = None


class QuestRequirement(ArcTrackerModel, frozen=True):
    quest_id: str


class ItemRequirement(ArcTrackerModel, frozen=True):
    item_id: str


class StationRequirement(ArcTrackerModel, frozen=True):
    station: CraftBench
    level: int


class ResearchPoints(ArcTrackerModel, frozen=True):
    station: t.Literal["research_station"]
    level: int
    points: int


class Research(ResearchPoints, frozen=True):
    cost: dict[str, int]
    requires: list[QuestRequirement] = Field(default_factory=list)
    offer_id: int


class Upgrade(ArcTrackerModel, frozen=True):
    to: str
    cost: dict[str, int]
    requires: list[ItemRequirement | StationRequirement] = Field(
        default_factory=list
    )


class PhasedOut(ArcTrackerModel, frozen=True):
    since: str
    lost: list[str]


class RepairMaterials(ArcTrackerModel, frozen=True):
    # This legacy field uses snake case in the source data.
    durability_increase: int = Field(alias="durability_increase")
    materials: dict[str, int] | None


class Effect(ArcTrackerModel, frozen=True):
    value: str | int | float
    labels: dict[str, str]
    texts: dict[str, str] | None = None

    @model_validator(mode="before")
    @classmethod
    def _collect_labels(cls, value: object) -> object:
        if not isinstance(value, dict):
            return value
        data = t.cast("dict[str, object]", value)
        if "labels" in data:
            return data
        return {
            "value": data.get("value"),
            "texts": data.get("texts"),
            "labels": {
                key: label
                for key, label in data.items()
                if key not in {"value", "texts"}
            },
        }


class BaseArcItem(ArcTrackerModel, frozen=True):
    id: str
    name: EnglishText
    description: EnglishText | None = None
    community: list[str] | None = Field(default=None, alias="_community")
    rarity: RarityType
    stack_size: int
    image_filename: str
    updated_at: ItemDate
    added_in: str
    mechanics: Mechanics | None = None
    # Effect labels are localized like names; values can include units.
    effects: dict[str, Effect] | None = None


class ArcItemCommon(BaseArcItem, frozen=True):
    # The dataset omits these for some quest items and unlocks.
    value: int | None = None
    weight_kg: float | None = None


class ArcItemRecyclable(ArcItemCommon, frozen=True):
    recycles_into: dict[str, int] | None = None
    salvages_into: dict[str, int] | None = None


class ArcItemPotentiallyRepairable(ArcItemRecyclable, frozen=True):
    repair_cost: dict[str, int] | None = None
    repair_durability: float | None = None


class ArcItemCraftable(ArcItemCommon, frozen=True):
    # Upgraded weapons may specify a bench without a direct crafting recipe.
    craft_bench: CraftBench | list[CraftBench] | None = None
    station_level_required: int = 1
    craft_skills: (
        dict[CraftBench, list[t.Literal["surv_3r", "surv_5c"]]] | None
    ) = None
    recipe: dict[str, int] | None = None
    blueprint_locked: bool = False
    vendors: list[VendorTrade] = Field(default_factory=list)


class ArcBlueprint(ArcItemCommon, frozen=True):
    type: t.Literal["Blueprint"]
    research: list[Research] = Field(default_factory=list)


class ArcDesign(ArcItemCommon, frozen=True):
    type: t.Literal["Design"]
    research: list[Research] = Field(default_factory=list)


class ArcStencil(ArcItemCommon, frozen=True):
    type: t.Literal["Stencil"]


class ArcMaterial(ArcItemCraftable, ArcItemRecyclable, frozen=True):
    """Materials share loot, recycling, and optional crafting fields."""

    type: t.Literal[
        "Basic Material", "Topside Material", "Refined Material", "Recyclable"
    ]
    found_in: str | None = None
    tip: str | None = None
    phased_out: PhasedOut | None = None


class ArcQuickUse(ArcItemCraftable, ArcItemPotentiallyRepairable, frozen=True):
    type: t.Literal["Quick Use"]
    found_in: str | None = None


class ArcNature(ArcItemRecyclable, frozen=True):
    type: t.Literal["Nature"]
    found_in: str


class ArcResearch(BaseArcItem, frozen=True):
    type: t.Literal["Research"]
    research: list[Research]


class ArcAmmunition(ArcItemCraftable, frozen=True):
    type: t.Literal["Ammunition"]
    compatible_with: list[str]
    craft_quantity: int


class ArcWeapon(ArcItemCraftable, ArcItemPotentiallyRepairable, frozen=True):
    """Weapon categories use the same stats, slots, and upgrade structure."""

    type: t.Literal[
        "Assault Rifle",
        "Battle Rifle",
        "Hand Cannon",
        "LMG",
        "Pistol",
        "SMG",
        "Shotgun",
        "Sniper Rifle",
        "Special",
    ]
    is_weapon: t.Literal[True]
    mod_slots: dict[str, list[str]] | None = None
    damage: float | None = None
    fire_rate: float | None = None
    range: float | None = None
    stability: float | None = None
    agility: float | None = None
    stealth: float | None = None
    durability: int | None = None
    increased_fire_rate: float | None = None
    reduced_durability_burn_rate: float | None = None
    reduced_reload_time: float | None = None
    repair_materials: RepairMaterials | None = None
    upgrade_cost: dict[str, int] | None = None
    upgrades_to: str | None = None
    upgrades: list[Upgrade] = Field(default_factory=list)


class ArcAugment(ArcItemCraftable, ArcItemPotentiallyRepairable, frozen=True):
    type: t.Literal["Augment"]


class ArcShield(ArcItemCraftable, ArcItemPotentiallyRepairable, frozen=True):
    type: t.Literal["Shield"]
    damage_mitigation: float
    durability: int
    movement_speed_modifier: float
    shield_charge: int


class ArcModification(ArcItemCraftable, ArcItemRecyclable, frozen=True):
    type: t.Literal["Modification"]
    compatible_with: list[str]
    phased_out: PhasedOut | None = None


class ArcKey(ArcItemCraftable, frozen=True):
    type: t.Literal["Key"]
    note: str | None = Field(default=None, alias="_note")
    found_in: str | None = None
    quest_item: bool = False
    video_url: str | None = None


class ArcTrinket(ArcItemCommon, frozen=True):
    type: t.Literal["Trinket"]
    found_in: str | None = None
    quest_item: bool = False


class ArcMisc(ArcItemCommon, frozen=True):
    type: t.Literal["Misc"]
    found_in: str | None = None
    research_points: list[ResearchPoints] = Field(default_factory=list)


class ArcOutpostFurniture(ArcItemRecyclable, frozen=True):
    type: t.Literal["Outpost Furniture"]


class ArcOutpostRoom(BaseArcItem, frozen=True):
    type: t.Literal["Outpost Room"]


AnyArcItem: t.TypeAlias = t.Annotated[
    ArcBlueprint
    | ArcDesign
    | ArcStencil
    | ArcMaterial
    | ArcQuickUse
    | ArcNature
    | ArcResearch
    | ArcAmmunition
    | ArcWeapon
    | ArcAugment
    | ArcShield
    | ArcModification
    | ArcKey
    | ArcTrinket
    | ArcMisc
    | ArcOutpostFurniture
    | ArcOutpostRoom,
    Field(discriminator="type"),
]
ArcItemTypeAdapter = TypeAdapter[AnyArcItem](AnyArcItem)


class ItemCatalog(ArcTrackerModel, frozen=True):
    version: str
    generated_at: dt.datetime
    items: list[AnyArcItem]
    item_count: int
