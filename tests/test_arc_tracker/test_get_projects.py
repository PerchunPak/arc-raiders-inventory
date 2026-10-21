import datetime as dt

import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.projects import (
    Project,
    ProjectCategoryRequirement,
)
from arc_raiders_inventory.arc_tracker.models.root import ProjectCatalog


@pytest.fixture
def project_data() -> dict[str, object]:
    return {
        "version": "1",
        "generatedAt": "2026-10-20T21:30:05Z",
        "totalProjects": 1,
        "projects": {
            "test_project": {
                "id": "test_project",
                "disabled": False,
                "name": {"en": "Test project"},
                "description": {"en": "Build a display."},
                "startDate": 1756080000,
                "endDate": 2524521600,
                "phases": [
                    {
                        "phase": 1,
                        "name": {"en": "First phase"},
                        "description": {"en": "Collect parts."},
                        "requirementItemIds": [
                            {
                                "itemId": "wires",
                                "quantity": 3,
                                "rewardItemIds": [
                                    {"itemId": "credits", "quantity": 100}
                                ],
                            }
                        ],
                        "requirementCategories": [
                            {
                                "category": "ArcDamage",
                                "kind": "damage_tiers",
                                "valueRequired": 1000,
                                "tiers": [500, 1000],
                                "questGameAssetId": "123",
                                "rewardItemId": "skill_point",
                                "localizations": {"en": "Damage ARC"},
                            }
                        ],
                        "rewards": [{"itemId": "credits", "quantity": 200}],
                    }
                ],
                "cosmeticRewards": [
                    {
                        "cosmeticId": "test-outfit",
                        "setting": "color",
                        "option": "gray",
                    }
                ],
            }
        },
    }


async def test_get_projects(
    arc_tracker_api: ArcTrackerAPI,
    httpx2_mock: respx.Router,
    project_data: dict[str, object],
) -> None:
    route = httpx2_mock.get(
        f"{BASE_URL}/projects", headers=arc_tracker_api.headers
    ).respond(json=project_data)

    result = await arc_tracker_api.get_projects()

    project = result["test_project"]
    assert isinstance(project, Project)
    assert project.name == "Test project"
    assert project.start_date == dt.datetime(2025, 8, 25, tzinfo=dt.UTC)
    phase = project.phases[0]
    assert phase.name == "First phase"
    assert phase.requirement_item_ids[0].reward_item_ids[0].quantity == 100
    assert phase.requirement_categories[0].tiers == [500, 1000]
    assert phase.requirement_categories[0].localizations == "Damage ARC"
    assert phase.rewards[0].quantity == 200
    assert project.cosmetic_rewards[0].option == "gray"
    assert project.rewards == []
    assert len(route.calls) == 1
    catalog = ProjectCatalog.model_validate(project_data)
    assert (
        ProjectCatalog.model_validate_json(catalog.model_dump_json()) == catalog
    )


async def test_get_projects_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/projects").respond(status_code=500)
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_projects()


def test_invalid_category_requirement() -> None:
    with pytest.raises(ValidationError):
        _ = ProjectCategoryRequirement.model_validate(
            {
                "category": "ArcDamage",
                "valueRequired": 1000,
                "tiers": ["many"],
            }
        )
