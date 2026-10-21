import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.hideout import HideoutModule
from arc_raiders_inventory.arc_tracker.models.root import HideoutCatalog


@pytest.fixture
def hideout_data() -> dict[str, object]:
    return {
        "version": "1",
        "generatedAt": "2026-10-20T21:30:05Z",
        "lastUpdated": "2026-10-20T21:30:05Z",
        "hideoutModules": {
            "research_station": {
                "id": "research_station",
                "name": {"en": "Research Station", "de": "Forschungsstation"},
                "maxLevel": 1,
                "levels": [
                    {
                        "level": 1,
                        "requirementItemIds": [
                            {"itemId": "wires", "quantity": 3}
                        ],
                        "requires": [{"outpostRooms": 1}],
                        "otherRequirements": ["5000 Coins"],
                        "description": "Research unlocks",
                        "image": "/images/hideout/research.png",
                    }
                ],
            },
            "workbench": {
                "id": "workbench",
                "name": {"en": "Workbench"},
                "maxLevel": 0,
                "levels": [],
            },
        },
        "totalModules": 2,
    }


async def test_get_hideouts(
    arc_tracker_api: ArcTrackerAPI,
    httpx2_mock: respx.Router,
    hideout_data: dict[str, object],
) -> None:
    route = httpx2_mock.get(
        f"{BASE_URL}/hideout", headers=arc_tracker_api.headers
    ).respond(json=hideout_data)

    result = await arc_tracker_api.get_hideouts()

    module = result["research_station"]
    assert isinstance(module, HideoutModule)
    assert module.name == "Research Station"
    level = module.levels[0]
    assert level.requirement_item_ids[0].item_id == "wires"
    assert level.requirement_item_ids[0].quantity == 3
    assert level.requires[0].outpost_rooms == 1
    assert level.other_requirements == ["5000 Coins"]
    assert result["workbench"].levels == []
    assert len(route.calls) == 1
    catalog = HideoutCatalog.model_validate(hideout_data)
    assert (
        HideoutCatalog.model_validate_json(catalog.model_dump_json()) == catalog
    )


async def test_get_hideouts_http_error(
    arc_tracker_api: ArcTrackerAPI, httpx2_mock: respx.Router
) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/hideout").respond(status_code=500)
    with pytest.raises(httpx2.HTTPStatusError):
        _ = await arc_tracker_api.get_hideouts()


def test_invalid_hideout_requirement() -> None:
    with pytest.raises(ValidationError):
        _ = HideoutModule.model_validate(
            {
                "id": "workbench",
                "name": "Workbench",
                "maxLevel": 1,
                "levels": [
                    {
                        "level": 1,
                        "requirementItemIds": [
                            {"itemId": "wires", "quantity": "many"}
                        ],
                    }
                ],
            }
        )
