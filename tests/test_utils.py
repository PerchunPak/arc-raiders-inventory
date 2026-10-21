from arc_raiders_inventory.utils import deepmerge_dicts


def test_deepmerge_preserves_nested_values_and_mutates_destination() -> None:
    nested: dict[str, object] = {"keep": True, "replace": "old"}
    destination: dict[str, object] = {"nested": nested, "other": 10}
    source: dict[str, object] = {"nested": {"replace": "new", "add": 5}}

    result = deepmerge_dicts(source, destination)

    assert result is destination
    assert result["nested"] is nested
    assert result == {
        "nested": {"keep": True, "replace": "new", "add": 5},
        "other": 10,
    }
    assert source == {"nested": {"replace": "new", "add": 5}}


def test_deepmerge_replaces_scalar_with_mapping() -> None:
    destination: dict[str, object] = {"logging": "old"}
    result = deepmerge_dicts({"logging": {"json": False}}, destination)
    assert result == {"logging": {"json": False}}
