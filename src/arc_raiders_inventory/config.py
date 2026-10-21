import dataclasses
import enum
import os
import typing as t

import yaml

from arc_raiders_inventory.utils import DATA_DIR, deepmerge_dicts

_CONFIG_AS_DICT: t.TypeAlias = dict[str, str | dict[str, str]]

CONFIG_FILE = DATA_DIR / "config.yml"
DEFAULT_CONFIG = """\
arc_tracker:
  # https://arctracker.io/developers/apps
  app_token: ...
  # https://arctracker.io/settings
  user_token: ...
logging:
  json: false
  per_module:
    arc_raiders_inventory: INFO
    # everything else
    '': WARNING
"""


@dataclasses.dataclass
class ArcTrackerSection:
    app_token: str
    user_token: str


class LoggingLevel(enum.IntEnum):
    TRACE = 5
    """Use only for tracing error without a debugger."""
    DEBUG = 10
    INFO = 20
    SUCCESS = 25
    WARNING = 30
    ERROR = 40
    CRITICAL = 50


@dataclasses.dataclass
class LoggingSection:
    json: bool
    per_module: dict[str, LoggingLevel]

    def __post_init__(self) -> None:
        for module, log_level in self.per_module.items():
            if isinstance(log_level, str):
                self.per_module[module] = LoggingLevel[log_level]


@dataclasses.dataclass
class Config:
    """Load config from multiple sources.

    The order is:
        - config.yml (in the same directory as this file)
        - environment variables
    This means, that sources can override each other. E.g. if database host is
    set both from yaml config and ENV variable, ENV variable takes precedence.
    """

    arc_tracker: ArcTrackerSection
    logging: LoggingSection

    @classmethod
    def setup(cls) -> t.Self:
        result: _CONFIG_AS_DICT = {}
        result = deepmerge_dicts(cls._load_from_yml(), result)
        result = deepmerge_dicts(cls._load_from_env(), result)

        result["arc_tracker"] = ArcTrackerSection(**result["arc_tracker"])  # pyright: ignore[reportArgumentType,reportCallIssue]
        result["logging"] = LoggingSection(**result["logging"])  # pyright: ignore[reportArgumentType,reportCallIssue]

        return cls(**result)  # pyright: ignore[reportArgumentType]

    @classmethod
    def _load_from_env(
        cls, prefix: str = "", to_load_from: object | None = None
    ) -> _CONFIG_AS_DICT:
        result: _CONFIG_AS_DICT = {}
        for field in dataclasses.fields(to_load_from or cls):  # pyright: ignore[reportArgumentType]
            env_key = (prefix + "_" + field.name).upper()
            if dataclasses.is_dataclass(field.type):
                result[field.name] = t.cast(
                    "dict[str, str]",
                    cls._load_from_env(
                        prefix=field.name, to_load_from=field.type
                    ),
                )
                continue

            if env_key in os.environ:
                result[field.name] = os.environ[env_key]

        return result

    @staticmethod
    def _load_from_yml() -> _CONFIG_AS_DICT:
        if not CONFIG_FILE.exists():
            CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
            _ = CONFIG_FILE.write_text(DEFAULT_CONFIG)

        with CONFIG_FILE.open("r") as f:
            data = yaml.safe_load(f)

        if isinstance(data, dict):
            return data  # pyright: ignore[reportUnknownVariableType]
        raise ValueError("The YAML file must contain a mapping at the root.")
