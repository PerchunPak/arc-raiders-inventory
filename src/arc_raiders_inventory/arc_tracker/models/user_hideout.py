from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel


class UserHideoutModule(ArcTrackerModel, frozen=True):
    id: str
    name: str
    current_level: int
    max_level: int


class UserHideoutSummary(ArcTrackerModel, frozen=True):
    total_modules: int
    total_levels: int
    max_total_levels: int
