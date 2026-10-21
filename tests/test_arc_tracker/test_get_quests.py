import datetime as dt
from pathlib import Path

import httpx2
import pytest
import respx
from pydantic import ValidationError

from arc_raiders_inventory.arc_tracker.api import ArcTrackerAPI, BASE_URL
from arc_raiders_inventory.arc_tracker.models.quests import (
    ObjectiveGroup,
    ObjectiveStep,
)
from arc_raiders_inventory.arc_tracker.models.root import QuestCatalog


@pytest.fixture
def quest_data() -> dict[str, object]:
    return {
        "id": "test_quest",
        "name": {"en": "Test quest", "de": "Testaufgabe"},
        "description": {"en": "Deliver wires."},
        "trader": "Shani",
        "objectives": [{"en": "Deliver three wires"}],
        "objectiveTree": {
            "type": "sequence",
            "id": "group",
            "oneRaid": True,
            "children": [
                {
                    "type": "step",
                    "id": "step",
                    "index": 0,
                    "items": [
                        {"itemId": "wires", "amount": 3, "anyTier": True}
                    ],
                    "itemUse": "consume",
                }
            ],
        },
        "requiredItemIds": [
            {"itemId": "wires", "quantity": 3, "questItem": True}
        ],
        "rewardItemIds": [{"itemId": "credits", "quantity": 100}],
        "xp": 1000,
        "previousQuestIds": [],
        "nextQuestIds": ["next_quest"],
        "updatedAt": "10/07/2026",
        "slug": "test-quest",
    }


async def test_get_quests(
    quest_data: dict[str, object], httpx2_mock: respx.Router
) -> None:
    route = httpx2_mock.get(f"{BASE_URL}/quests").respond(
        json={
            "version": "1",
            "generatedAt": "2026-10-20T21:30:05.508Z",
            "lastUpdated": "2026-10-13T00:00:00Z",
            "quests": {"test_quest": quest_data},
            "totalQuests": 1,
        }
    )
    headers = {"X-App-Key": "test-app", "Authorization": "Bearer test-user"}
    async with httpx2.AsyncClient() as client:
        result = await ArcTrackerAPI(
            client=client, headers=headers
        ).get_quests()

    quest = result["test_quest"]
    assert quest.name == "Test quest"
    assert quest.description == "Deliver wires."
    assert quest.objectives == ["Deliver three wires"]
    assert quest.updated_at == dt.date(2026, 10, 7)
    assert quest.required_item_ids[0].quest_item
    assert quest.reward_item_ids[0].quantity == 100
    assert quest.granted_item_ids == []
    assert isinstance(quest.objective_tree, ObjectiveGroup)
    assert quest.objective_tree.one_raid
    step = quest.objective_tree.children[0]
    assert isinstance(step, ObjectiveStep)
    assert step.items[0].item_id == "wires"
    assert step.items[0].amount == 3
    assert step.items[0].any_tier
    assert len(route.calls) == 1
    for key, value in headers.items():
        assert route.calls[0].request.headers[key] == value  # pyright: ignore[reportUnknownMemberType]


async def test_get_quests_http_error(httpx2_mock: respx.Router) -> None:
    _ = httpx2_mock.get(f"{BASE_URL}/quests").respond(status_code=401)
    async with httpx2.AsyncClient() as client:
        with pytest.raises(httpx2.HTTPStatusError):
            _ = await ArcTrackerAPI(client=client, headers={}).get_quests()


def test_invalid_objective_item_amount() -> None:
    with pytest.raises(ValidationError):
        _ = ObjectiveStep.model_validate(
            {
                "type": "step",
                "id": "step",
                "index": 0,
                "items": [{"itemId": "wires", "amount": "many"}],
            }
        )


def test_full_quest_catalog() -> None:
    path = Path(__file__).resolve().parents[2] / "data" / "quests.json"
    if not path.exists():
        pytest.skip("The local quests.json dataset is not available.")
    catalog = QuestCatalog.model_validate_json(path.read_bytes())
    assert len(catalog.quests) == catalog.total_quests
    assert all(key == quest.id for key, quest in catalog.quests.items())
    assert (
        QuestCatalog.model_validate_json(catalog.model_dump_json()) == catalog
    )
