from pydantic import Field

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.items import EnglishText


class HideoutItemRequirement(ArcTrackerModel, frozen=True):
    item_id: str
    quantity: int


class HideoutUnlockRequirement(ArcTrackerModel, frozen=True):
    outpost_rooms: int


class HideoutLevel(ArcTrackerModel, frozen=True):
    level: int
    requirement_item_ids: list[HideoutItemRequirement]
    requires: list[HideoutUnlockRequirement] = Field(default_factory=list)
    other_requirements: list[str] = Field(default_factory=list)
    description: EnglishText | None = None
    image: str | None = None


class HideoutModule(ArcTrackerModel, frozen=True):
    id: str
    name: EnglishText
    max_level: int
    levels: list[HideoutLevel]
