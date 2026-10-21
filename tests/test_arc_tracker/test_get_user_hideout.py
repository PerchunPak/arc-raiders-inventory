import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.root import UserHideout
from arc_raiders_inventory.arc_tracker.models.user_hideout import (
    UserHideoutModule,
)


@pytest.mark.parametrize("current_level", [0, 2, 3])
async def test_get_user_hideout(
    arc_tracker_api: ArcTrackerAPI,
    httpx2_mock: respx.Router,
    current_level: int,
) -> None:
    route = httpx2_mock.get(
        f"{BASE_URL}/v2/user/hideout", headers=arc_tracker_api.headers
    ).respond(
        json={
            "data": {
                "modules": [
                    {
                        "id": "equipment_bench",
                        "name": "Gear Bench",
                        "currentLevel": current_level,
                        "maxLevel": 3,
                    }
                ],
                "summary": {
                    "totalModules": 1,
                    "totalLevels": current_level,
                    "maxTotalLevels": 3,
                },
            }
        }
    )

    result = await arc_tracker_api.get_user_hideout()

    assert result.modules == [
        UserHideoutModule(
            id="equipment_bench",
            name="Gear Bench",
            current_level=current_level,
            max_level=3,
        )
    ]
    assert result.summary.total_modules == 1
    assert result.summary.total_levels == current_level
    assert result.summary.max_total_levels == 3
    assert len(route.calls) == 1
    assert UserHideout.model_validate_json(result.model_dump_json()) == result


async def test_get_user_hideout_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/v2/user/hideout").respond(status_code=403)
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_user_hideout()


def test_invalid_hideout_level() -> None:
    with pytest.raises(ValidationError):
        _ = UserHideoutModule.model_validate(
            {
                "id": "equipment_bench",
                "name": "Gear Bench",
                "currentLevel": "unknown",
                "maxLevel": 3,
            }
        )
