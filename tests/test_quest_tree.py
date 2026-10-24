import json
import sys
from graphlib import CycleError
from pathlib import Path
from typing import Any

import pytest

from scripts.quest_tree import (
    build_graph,
    layout,
    main,
    quest_status,
    render_edges,
    render_tree,
)


def quest(
    name: str,
    *,
    previous: tuple[str, ...] = (),
    following: tuple[str, ...] = (),
) -> dict[str, Any]:
    return {
        "name": {"en": name},
        "trader": "Shani",
        "previousQuestIds": list(previous),
        "nextQuestIds": list(following),
    }


def test_branch_and_merge() -> None:
    quests = {
        "root": quest("Root", following=("left", "right")),
        "left": quest("Left", previous=("root",)),
        "right": quest("Right"),
        "merge": quest("Merge", previous=("left", "right")),
        "isolated": quest("Isolated"),
    }
    parents = build_graph(quests)
    assert parents["left"] == {"root"}
    assert parents["right"] == {"root"}
    assert parents["merge"] == {"left", "right"}
    positions = layout(quests, parents)
    assert len(set(positions.values())) == len(quests)
    assert positions["merge"][1] == positions["isolated"][1]
    for child, prerequisites in parents.items():
        for parent in prerequisites:
            assert positions[child][1] < positions[parent][1]
    assert quest_status("merge", parents["merge"], {"left"}) == "locked"
    assert (
        quest_status("merge", parents["merge"], {"left", "right"})
        == "available"
    )
    assert quest_status("root", set(), {"root"}) == "completed"
    assert quest_status("isolated", set(), set()) == "available"


def test_binary_tree_layout() -> None:
    quests = {
        "7": quest("7", previous=("6", "5")),
        "6": quest("6", previous=("4", "3")),
        "5": quest("5", previous=("2", "1")),
        "4": quest("4"),
        "3": quest("3"),
        "2": quest("2"),
        "1": quest("1"),
    }
    parents = build_graph(quests)
    positions = layout(quests, parents)
    for child in ("7", "6", "5"):
        prerequisites = parents[child]
        assert positions[child][0] == sum(
            positions[p][0] for p in prerequisites
        ) / len(prerequisites)
        assert all(positions[child][1] < positions[p][1] for p in prerequisites)
    document = render_tree(quests, set())
    assert 'marker-end="url(#arrow)"' not in document


def test_long_edges_route_outside_cards() -> None:
    quests = {
        "final": quest("Final", previous=("middle", "first")),
        "middle": quest("Middle", previous=("first",)),
        "first": quest("First"),
    }
    parents = build_graph(quests)
    positions = layout(quests, parents)
    paths, width = render_edges(parents, positions)
    assert len(paths) == 3
    long_edge = next(
        path for path in paths if 'data-from="final" data-to="first"' in path
    )
    # The bypass lane is beyond every card's right edge.
    lane = int(long_edge.split(" H", 1)[1].split(" ", 1)[0])
    assert lane > max(x + 260 for x, _ in positions.values())
    assert width > lane
    short_edge = next(
        path for path in paths if 'data-from="final" data-to="middle"' in path
    )
    assert " C" in short_edge


@pytest.mark.parametrize("field", ["previousQuestIds", "nextQuestIds"])
def test_missing_dependency(field: str) -> None:
    record = quest("Root")
    record[field] = ["missing"]
    with pytest.raises(ValueError, match="missing"):
        _ = render_tree({"root": record}, set())


def test_cycle() -> None:
    with pytest.raises(CycleError):
        _ = render_tree(
            {
                "a": quest("A", previous=("b",)),
                "b": quest("B", previous=("a",)),
            },
            set(),
        )


def test_escaped_labels() -> None:
    document = render_tree({"a": quest('<script>"A" & B</script>')}, {"a"})
    assert '<script>"A"' not in document
    assert "&lt;script&gt;&quot;" in document
    assert 'class="quest completed"' in document
    assert "Completed: 1" in document


def test_cli(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    catalog = tmp_path / "quests.json"
    progress = tmp_path / "progress.json"
    output = tmp_path / "nested/tree.html"
    _ = catalog.write_text(
        json.dumps({"quests": {"root": quest("Root")}}), encoding="utf-8"
    )
    _ = progress.write_text(
        json.dumps({"quests": [{"id": "root", "completed": True}]}),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "quest_tree.py",
            "--quests",
            str(catalog),
            "--user-quests",
            str(progress),
            "--output",
            str(output),
        ],
    )
    main()
    assert "Completed: 1" in output.read_text(encoding="utf-8")


def test_empty_catalog() -> None:
    document = render_tree({}, set())
    assert "Completed: 0" in document
    assert "Available: 0" in document
