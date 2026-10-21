import datetime as dt

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.hideout import HideoutModule
from arc_raiders_inventory.arc_tracker.models.items import AnyArcItem
from arc_raiders_inventory.arc_tracker.models.loadout import LoadoutEquipment
from arc_raiders_inventory.arc_tracker.models.projects import Project
from arc_raiders_inventory.arc_tracker.models.quests import Quest
from arc_raiders_inventory.arc_tracker.models.stash import (
    StashCategory,
    StashCurrencies,
    StashItem,
    StashSlots,
)
from arc_raiders_inventory.arc_tracker.models.user_blueprints import (
    UserBlueprint,
    UserBlueprintSummary,
)
from arc_raiders_inventory.arc_tracker.models.user_hideout import (
    UserHideoutModule,
    UserHideoutSummary,
)
from arc_raiders_inventory.arc_tracker.models.user_projects import (
    UserProject,
    UserProjectSummary,
)
from arc_raiders_inventory.arc_tracker.models.user_quests import (
    UserQuest,
    UserQuestSummary,
)


class ItemCatalog(ArcTrackerModel, frozen=True):
    version: str
    generated_at: dt.datetime
    items: list[AnyArcItem]
    item_count: int


class QuestCatalog(ArcTrackerModel, frozen=True):
    version: str
    generated_at: dt.datetime
    last_updated: dt.datetime
    quests: dict[str, Quest]
    total_quests: int


class HideoutCatalog(ArcTrackerModel, frozen=True):
    version: str
    generated_at: dt.datetime
    last_updated: dt.datetime
    hideout_modules: dict[str, HideoutModule]
    total_modules: int


class ProjectCatalog(ArcTrackerModel, frozen=True):
    version: str
    generated_at: dt.datetime
    projects: dict[str, Project]
    total_projects: int


class Loadout(ArcTrackerModel, frozen=True):
    loadout: LoadoutEquipment
    synced_at: dt.datetime
    changed_at: dt.datetime
    value: int
    source: str


class UserQuests(ArcTrackerModel, frozen=True):
    quests: list[UserQuest]
    summary: UserQuestSummary


class UserHideout(ArcTrackerModel, frozen=True):
    modules: list[UserHideoutModule]
    summary: UserHideoutSummary


class UserProjects(ArcTrackerModel, frozen=True):
    projects: list[UserProject]
    summary: UserProjectSummary


class UserBlueprints(ArcTrackerModel, frozen=True):
    blueprints: list[UserBlueprint]
    summary: UserBlueprintSummary


class Stash(ArcTrackerModel, frozen=True):
    items: list[StashItem]
    currencies: StashCurrencies
    slots: StashSlots
    synced_at: dt.datetime
    value: int
    categories: list[StashCategory]
    overflow: list[StashItem]
    source: str
