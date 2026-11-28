from dataclasses import dataclass
from threading import Lock


@dataclass(frozen=True)
class Item:
    id: int
    name: str
    quantity: int
    price_cents: int


class CartStore:
    """The one cart, in memory; assigns each item its id."""

    def __init__(self) -> None:
        self._items: list[Item] = []
        self._lock = Lock()

    def add(self, name: str, quantity: int, price_cents: int) -> Item:
        with self._lock:
            item = Item(len(self._items) + 1, name, quantity, price_cents)
            self._items.append(item)
        return item
