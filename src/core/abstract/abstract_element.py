from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

from uuid_extensions import uuid7str


class AbstractElement(ABC):
    _id: str
    _label: str | None
    _attributes: dict[str, Any]

    def __init__(self, label: str | None = None, **kwargs: Any) -> None:
        id = uuid7str()
        self._id = id[id.rindex("-") + 1 :]
        self._label = label
        self._attributes = {**kwargs}

    def get_id(self) -> str:
        return self._id

    def get_label(self) -> str | None:
        return self._label

    def get(self, key: str) -> Any | None:
        return self._attributes.get(key)

    def get_attributes(self) -> dict[str, Any]:
        return self._attributes

    def set_label(self, label: str | None) -> None:
        self._label = label

    def set(self, key: str, new_value: Any) -> None:
        if key not in self._attributes:
            return

        self._attributes[key] = new_value

    def remove(self, key: str) -> None:
        if key not in self._attributes:
            return

        del self._attributes[key]

    def __eq__(self, value: object) -> bool:
        return isinstance(value, AbstractElement) and self._id == value.get_id()

    def __ne__(self, value: object) -> bool:
        return isinstance(value, AbstractElement) and self._id != value.get_id()

    @abstractmethod
    def __str__(self) -> str: ...
