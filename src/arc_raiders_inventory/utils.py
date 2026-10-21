import os
import pathlib
import typing as t
from collections.abc import Mapping

BASE_DIR = pathlib.Path(__file__).parent.parent.parent
DATA_DIR = pathlib.Path(os.environ.get("DATA_DIR", BASE_DIR / "data"))

INJECTED: t.Any = object
"""Used as a default for dependency-injected parameters."""


def deepmerge_dicts(
    source: Mapping[str, t.Any], destination: dict[str, t.Any]
) -> dict[str, t.Any]:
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
        if isinstance(value, Mapping):
            mapping = t.cast("Mapping[str, object]", value)
            existing = destination.get(key)
            node = (
                t.cast("dict[str, object]", existing)
                if isinstance(existing, dict)
                else {}
            )
            destination[key] = deepmerge_dicts(mapping, node)
        else:
            destination[key] = value

    return destination
