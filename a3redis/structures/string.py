from typing import cast

from .base_structure import BaseStructure


class String(BaseStructure):
    def get(self) -> str:
        return cast(str, self.rdb.get(self.main_key))

    def set(self, value: str | int) -> bool:
        return cast(bool, self.rdb.set(self.main_key, value))

    def set_if_not_exists(self, value: str | int) -> bool:
        return self.rdb.setnx(self.main_key, value)

    def increase(self, amount: int = 1) -> int:
        return self.rdb.incr(self.main_key, amount)
