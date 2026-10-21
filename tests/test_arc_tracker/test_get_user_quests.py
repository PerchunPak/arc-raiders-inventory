import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.root import UserQuests
from arc_raiders_inventory.arc_tracker.models.user_quests import UserQuest


@pytest.mark.parametrize("completed", [True, False])
async def test_get_user_quests(
    arc_tracker_api: ArcTrackerAPI,
    httpx2_mock: respx.Router,
    *,
    completed: bool,
) -> None:
    route = httpx2_mock.get(
        f"{BASE_URL}/v2/user/quests", headers=arc_tracker_api.headers
    ).respond(
        json={
            "data": {
                "quests": [
                    {
                        "id": "test_quest",
                        "name": "Test quest",
                        "trader": "Shani",
                        "completed": completed,
                    }
                ],
                "summary": {
                    "total": 1,
                    "completed": int(completed),
                    "incomplete": int(not completed),
                },
            },
            "meta": {"requestId": "test-request"},
        }
    )

    result = await arc_tracker_api.get_user_quests()

    assert result.quests == [
        UserQuest(
            id="test_quest",
            name="Test quest",
            trader="Shani",
            completed=completed,
        )
    ]
    assert result.summary.completed == int(completed)
    assert result.summary.incomplete == int(not completed)
    assert len(route.calls) == 1
    assert UserQuests.model_validate_json(result.model_dump_json()) == result


async def test_get_user_quests_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/v2/user/quests").respond(status_code=403)
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_user_quests()


async def test_get_user_quests_invalid_progress(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/v2/user/quests").respond(
        json={
            "data": {
                "quests": [
                    {
                        "id": "test",
                        "name": "Test",
                        "trader": "Shani",
                        "completed": "unknown",
                    }
                ],
                "summary": {"total": 1, "completed": 0, "incomplete": 1},
            }
        }
    )
    with pytest.raises(ValidationError):
        _ = await arc_tracker_api.get_user_quests()
