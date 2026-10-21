import typing as t

from pydantic import Field

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.items import AnyArcItem


class LoadoutItem(ArcTrackerModel, frozen=True):
    item: AnyArcItem
    name: str
    quantity: int
    slot_index: int


class LoadoutDurableItem(LoadoutItem, frozen=True):
    durability_percent: int


class LoadoutWeapon(LoadoutItem, frozen=True):
    attachments: list[AnyArcItem]
    durability_percent: int | None = None


AnyLoadoutItem: t.TypeAlias = t.Annotated[
    LoadoutWeapon | LoadoutDurableItem | LoadoutItem,
    Field(union_mode="left_to_right"),
]


class LoadoutSlotCounts(ArcTrackerModel, frozen=True):
    backpack: int
    quick_items: int
    safe_pocket: int
    augmented_slots: int


class LoadoutEquipment(ArcTrackerModel, frozen=True):
    augment: AnyLoadoutItem | None
    shield: AnyLoadoutItem | None
    weapon1: AnyLoadoutItem | None
    weapon2: AnyLoadoutItem | None
    backpack: list[AnyLoadoutItem]
    quick_items: list[AnyLoadoutItem]
    safe_pocket: list[AnyLoadoutItem]
    augmented_slots: list[AnyLoadoutItem]
    other: list[AnyLoadoutItem]
    slot_counts: LoadoutSlotCounts
