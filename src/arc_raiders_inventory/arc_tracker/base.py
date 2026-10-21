from pydantic import BaseModel, ConfigDict, alias_generators


class ArcTrackerModel(BaseModel, frozen=True):
    model_config: ConfigDict = ConfigDict(  # pyright: ignore[reportIncompatibleVariableOverride]
        extra="forbid",
        alias_generator=alias_generators.to_camel,
        validate_by_name=True,
    )
