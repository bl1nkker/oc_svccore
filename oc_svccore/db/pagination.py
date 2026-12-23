from math import ceil
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class Pagination(BaseModel, Generic[T]):
    # Items are usually ORM objects, which pydantic only checks by isinstance.
    model_config = ConfigDict(arbitrary_types_allowed=True)

    content: list[T]
    total_elements: int
    number: int
    size: int

    @property
    def total_pages(self) -> int:
        return ceil(self.total_elements / self.size)
