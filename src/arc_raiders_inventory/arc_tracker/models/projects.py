import datetime as dt

from pydantic import Field

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel
from arc_raiders_inventory.arc_tracker.models.items import EnglishText


class ProjectReward(ArcTrackerModel, frozen=True):
    item_id: str
    quantity: int


class ProjectItemRequirement(ProjectReward, frozen=True):
    reward_item_ids: list[ProjectReward] = Field(default_factory=list)


class ProjectCategoryRequirement(ArcTrackerModel, frozen=True):
    category: str
    value_required: int
    localizations: EnglishText | None = None
    kind: str | None = None
    tiers: list[int] = Field(default_factory=list)
    quest_game_asset_id: str | None = None
    reward_item_id: str | None = None


class CosmeticReward(ArcTrackerModel, frozen=True):
    cosmetic_id: str
    setting: str | None = None
    option: str | None = None


class ProjectPhase(ArcTrackerModel, frozen=True):
    phase: int
    name: EnglishText
    description: EnglishText
    requirement_item_ids: list[ProjectItemRequirement]
    requirement_categories: list[ProjectCategoryRequirement] = Field(
        default_factory=list
    )
    rewards: list[ProjectReward] = Field(default_factory=list)
    cosmetic_rewards: list[CosmeticReward] = Field(default_factory=list)


class Project(ArcTrackerModel, frozen=True):
    id: str
    disabled: bool
    name: EnglishText
    description: EnglishText
    phases: list[ProjectPhase]
    rewards: list[ProjectReward] = Field(default_factory=list)
    cosmetic_rewards: list[CosmeticReward] = Field(default_factory=list)
    start_date: dt.datetime
    end_date: dt.datetime
