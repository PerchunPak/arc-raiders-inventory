import typing as t

from loguru import logger
from pydantic import BaseModel, ConfigDict, alias_generators, model_validator


class ArcTrackerModel(BaseModel, frozen=True):
    model_config: ConfigDict = ConfigDict(  # pyright: ignore[reportIncompatibleVariableOverride]
        extra="allow",
        alias_generator=alias_generators.to_camel,
        validate_by_name=True,
    )

    @model_validator(mode="after")
    def _warn_on_unknown_field(self) -> t.Self:
        if self.__pydantic_extra__:
            class_name = self.__class__.__name__
            logger.warning(
                f"Got unknown fields in model {class_name}:\n"
                f"{self.__pydantic_extra__}"
            )
        return self
