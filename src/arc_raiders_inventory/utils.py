import os
import pathlib
import typing as t

BASE_DIR = pathlib.Path(__file__).parent.parent.parent
DATA_DIR = pathlib.Path(os.environ.get("DATA_DIR", BASE_DIR / "data"))

INJECTED: t.Any = object
"""Used as a default for dependency-injected parameters."""


def deepmerge_dicts(
    source: dict[t.Any, t.Any], destination: dict[t.Any, t.Any]
) -> dict[t.Any, t.Any]:
    """https://stackoverflow.com/a/20666342.

    >>> a = {"first": {"all_rows": {"pass": "dog", "number": "1"}}}
    >>> b = {"first": {"all_rows": {"fail": "cat", "number": "5"}}}
    >>> deepmerge_dicts(b, a) == {
    ...     "first": {
    ...         "all_rows": {
    ...             "pass": "dog",
    ...             "fail": "cat",
    ...             "number": "5",
    ...         }
    ...     }
    ... }
    True
    """
    for key, value in source.items():
        if isinstance(value, dict):
            # get node or create one
            node = destination.setdefault(key, {})
            _ = deepmerge_dicts(value, node)  # pyright: ignore[reportUnknownArgumentType]
        else:
            destination[key] = value

    return destination
