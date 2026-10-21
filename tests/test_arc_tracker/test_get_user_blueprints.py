import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.root import UserBlueprints
from arc_raiders_inventory.arc_tracker.models.user_blueprints import (
    UserBlueprint,
    UserBlueprintCounts,
)


@pytest.mark.parametrize("learned", [True, False])
async def test_get_user_blueprints(
    arc_tracker_api: ArcTrackerAPI,
    httpx2_mock: respx.Router,
    *,
    learned: bool,
) -> None:
    counts = {"total": 1, "learned": int(learned), "missing": int(not learned)}
    route = httpx2_mock.get(
        f"{BASE_URL}/v2/user/blueprints", headers=arc_tracker_api.headers
    ).respond(
        json={
            "data": {
                "blueprints": [
                    {
                        "id": "test_blueprint",
                        "name": "Test Blueprint",
                        "category": "Weapons",
                        "rarity": "Common",
                        "learned": learned,
                        "targetItemId": "test_weapon",
                    }
                ],
                "summary": {
                    **counts,
                    "byCategory": {
                        "Weapons": counts,
                        "Other": {"total": 0, "learned": 0, "missing": 0},
                    },
                },
            }
        }
    )

    result = await arc_tracker_api.get_user_blueprints()

    blueprint = result.blueprints[0]
    assert isinstance(blueprint, UserBlueprint)
    assert blueprint.learned == learned
    assert blueprint.target_item_id == "test_weapon"
    assert result.summary.learned == int(learned)
    assert result.summary.missing == int(not learned)
    assert result.summary.by_category[
        "Weapons"
    ] == UserBlueprintCounts.model_validate(counts)
    assert result.summary.by_category["Other"].total == 0
    assert len(route.calls) == 1
    assert (
        UserBlueprints.model_validate_json(result.model_dump_json()) == result
    )


async def test_get_user_blueprints_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/v2/user/blueprints").respond(
        status_code=403
    )
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_user_blueprints()


def test_invalid_blueprint_counts() -> None:
    with pytest.raises(ValidationError):
        _ = UserBlueprintCounts.model_validate(
            {"total": 1, "learned": "unknown", "missing": 1}
        )
