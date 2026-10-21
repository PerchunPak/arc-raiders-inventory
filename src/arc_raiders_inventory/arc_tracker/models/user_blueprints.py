from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.items import RarityType


class UserBlueprint(ArcTrackerModel, frozen=True):
    id: str
    name: str
    category: str
    rarity: RarityType
    learned: bool
    target_item_id: str


class UserBlueprintCounts(ArcTrackerModel, frozen=True):
    total: int
    learned: int
    missing: int


class UserBlueprintSummary(UserBlueprintCounts, frozen=True):
    by_category: dict[str, UserBlueprintCounts]
