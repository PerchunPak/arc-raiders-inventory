from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel


class UserQuest(ArcTrackerModel, frozen=True):
    id: str
    name: str
    trader: str
    completed: bool


class UserQuestSummary(ArcTrackerModel, frozen=True):
    total: int
    completed: int
    incomplete: int
