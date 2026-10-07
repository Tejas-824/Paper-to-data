from dataclasses import dataclass
from typing import Callable

from pydantic import BaseModel, ConfigDict


class LooseModel(BaseModel):
    model_config = ConfigDict(coerce_numbers_to_str=True)


@dataclass
class DocType:
    name: str
    schema: type[BaseModel]
    prompt_version: str
    validator: Callable[[BaseModel], list[dict]]
    key_fields: list[str]  # these decide the overall confidence