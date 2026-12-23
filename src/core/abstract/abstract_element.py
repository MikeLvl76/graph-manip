from __future__ import annotations

from abc import ABC, abstractmethod

from uuid_extensions import uuid7str


class AbstractElement(ABC):
    _id: str
    _label: str | None

    def __init__(self) -> None:
        id = uuid7str()
        self._id = id[id.rindex("-") + 1 :]

    def get_id(self) -> str:
        return self._id

    def get_label(self) -> str | None:
        return self._label

    def set_label(self, label: str | None) -> None:
        self._label = label

    def __eq__(self, value: object) -> bool:
        return isinstance(value, AbstractElement) and self._id == value.get_id()

    def __ne__(self, value: object) -> bool:
        return isinstance(value, AbstractElement) and self._id != value.get_id()

    @abstractmethod
    def __str__(self) -> str: ...
