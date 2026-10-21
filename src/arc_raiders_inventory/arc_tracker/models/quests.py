from __future__ import annotations

import typing as t

from pydantic import Field

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.items import EnglishText, ItemDate  # ruff: ignore[typing-only-first-party-import]


class QuestItem(ArcTrackerModel, frozen=True):
    item_id: str
    quantity: int
    quest_item: bool = False


class ObjectiveItem(ArcTrackerModel, frozen=True):
    item_id: str
    amount: int
    any_tier: bool = False


class ObjectiveStep(ArcTrackerModel, frozen=True):
    type: t.Literal["step"]
    id: str
    index: int
    amount: int | None = None
    items: list[ObjectiveItem] = Field(default_factory=list)
    item_use: t.Literal["bring", "consume"] | None = None
    items_any_of: bool = False
    optional: bool = False


class ObjectiveGroup(ArcTrackerModel, frozen=True):
    type: t.Literal["all", "any", "choose", "count", "sequence"]
    id: str
    children: list[QuestObjective]
    label: EnglishText | None = None
    one_raid: bool = False
    need: int | None = None


QuestObjective: t.TypeAlias = t.Annotated[
    ObjectiveStep | ObjectiveGroup, Field(discriminator="type")
]


class Quest(ArcTrackerModel, frozen=True):
    id: str
    name: EnglishText
    description: EnglishText
    trader: str
    map: list[str] = Field(default_factory=list)
    kind: str | None = None
    objectives: list[EnglishText]
    objective_tree: QuestObjective
    required_item_ids: list[QuestItem] = Field(default_factory=list)
    granted_item_ids: list[QuestItem] = Field(default_factory=list)
    reward_item_ids: list[QuestItem]
    optional_rewards: list[QuestItem] = Field(default_factory=list)
    xp: int
    previous_quest_ids: list[str]
    next_quest_ids: list[str]
    updated_at: ItemDate
    video_url: str | None = None
    slug: str
