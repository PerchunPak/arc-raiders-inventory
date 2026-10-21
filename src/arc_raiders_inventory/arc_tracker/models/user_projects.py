from pydantic import Field

from arc_raiders_inventory.arc_tracker.models.base import ArcTrackerModel


class UserProjectItemRequirement(ArcTrackerModel, frozen=True):
    item_id: str
    required: int
    submitted: int


class UserProjectCategoryRequirement(ArcTrackerModel, frozen=True):
    category: str
    required: int
    submitted: int


class UserProjectPhase(ArcTrackerModel, frozen=True):
    phase: int
    name: str
    completed: bool
    requirements: list[UserProjectItemRequirement] = Field(default_factory=list)
    category_requirements: list[UserProjectCategoryRequirement] = Field(
        default_factory=list
    )


class UserProject(ArcTrackerModel, frozen=True):
    id: str
    name: str
    phases: list[UserProjectPhase]
    completed_phases: int
    total_phases: int
    fully_completed: bool


class UserProjectSummary(ArcTrackerModel, frozen=True):
    total_projects: int
    fully_completed_projects: int
    incomplete_projects: int
