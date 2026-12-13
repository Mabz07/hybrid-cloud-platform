from abc import ABC, abstractmethod
from typing import Any


class BaseTargetAdapter(ABC):
    target_key: str
    display_name: str
    mode: str

    @abstractmethod
    def is_configured(self) -> bool:
        ...

    @abstractmethod
    def check_health(self) -> dict[str, Any]:
        ...