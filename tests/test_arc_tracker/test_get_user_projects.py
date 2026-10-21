import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.root import UserProjects
from arc_raiders_inventory.arc_tracker.models.user_projects import (
    UserProject,
    UserProjectPhase,
)


async def test_get_user_projects(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    route = httpx2_mock.get(
        f"{BASE_URL}/v2/user/projects", headers=arc_tracker_api.headers
    ).respond(
        json={
            "data": {
                "projects": [
                    {
                        "id": "test_project",
                        "name": "Test project",
                        "phases": [
                            {
                                "phase": 1,
                                "name": "Parts",
                                "completed": True,
                                "requirements": [
                                    {
                                        "itemId": "wires",
                                        "required": 3,
                                        "submitted": 3,
                                    }
                                ],
                            },
                            {
                                "phase": 2,
                                "name": "Combat",
                                "completed": False,
                                "categoryRequirements": [
                                    {
                                        "category": "ArcDamage",
                                        "required": 1000,
                                        "submitted": 500,
                                    }
                                ],
                            },
                        ],
                        "completedPhases": 1,
                        "totalPhases": 2,
                        "fullyCompleted": False,
                    }
                ],
                "summary": {
                    "totalProjects": 1,
                    "fullyCompletedProjects": 0,
                    "incompleteProjects": 1,
                },
            }
        }
    )

    result = await arc_tracker_api.get_user_projects()

    project = result.projects[0]
    assert isinstance(project, UserProject)
    assert project.completed_phases == 1
    assert not project.fully_completed
    assert project.phases[0].completed
    assert project.phases[0].requirements[0].item_id == "wires"
    assert project.phases[0].requirements[0].submitted == 3
    assert project.phases[0].category_requirements == []
    assert project.phases[1].requirements == []
    assert project.phases[1].category_requirements[0].submitted == 500
    assert result.summary.incomplete_projects == 1
    assert len(route.calls) == 1
    assert UserProjects.model_validate_json(result.model_dump_json()) == result


async def test_get_user_projects_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/v2/user/projects").respond(status_code=403)
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_user_projects()


def test_invalid_project_submission() -> None:
    with pytest.raises(ValidationError):
        _ = UserProjectPhase.model_validate(
            {
                "phase": 1,
                "name": "Parts",
                "completed": False,
                "requirements": [
                    {"itemId": "wires", "required": 3, "submitted": "many"}
                ],
            }
        )
