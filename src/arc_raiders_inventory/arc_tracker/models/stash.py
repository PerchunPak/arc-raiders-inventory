# ruff: file-ignore[typing-only-standard-library-import, typing-only-first-party-import]
from __future__ import annotations

import datetime as dt

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.items import AnyArcItem


class StashItem(ArcTrackerModel, frozen=True):
    item: AnyArcItem
    name: str
    quantity: int
    slot_index: int
    category: StashCategory


class StashDurableItem(StashItem, frozen=True):
    durability_percent: int


class StashWeapon(StashItem, frozen=True):
    attachments: list[AnyArcItem]
    durability_percent: int | None = None


class StashCurrencies(ArcTrackerModel, frozen=True):
    credits: int | None
    cred: int | None
    raider_tokens: int | None
    xp: int | None


class StashSlots(ArcTrackerModel, frozen=True):
    used: int
    max: int


class StashCategory(ArcTrackerModel, frozen=True):
    key: str
    stacks: int
    value: int
    observed_at: dt.datetime
    changed_at: dt.datetime
    source: str
