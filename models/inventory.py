import logging
from collections import defaultdict


class Inventory:
    def __init__(self, inventory_items: list[dict], max_items: int):
        self.items = self.from_api(inventory_items=inventory_items)
        self.current_items = self.total_items(self.items)
        self.max_items = max_items

        self.logger = logging.getLogger(__name__)

    @property
    def is_full(self) -> bool:
        return self.current_items >= self.max_items

    @property
    def is_empty(self) -> bool:
        return self.current_items == 0

    @property
    def free_slots(self) -> int:
        return self.max_items - self.current_items

    @property
    def icon(self) -> str:
        return "🎒"

    def update_from_data_response(self, items: list[dict]):
        self.items = self.from_api(items)
        self.current_items = self.total_items(self.items)

    def from_api(self, inventory_items: list[dict]) -> defaultdict[str, int]:
        # Input example:
        # inventory_items = [{'slot': 1, 'code': '', 'quantity': 0}, {'slot': 2, 'code': 'ash_wood', 'quantity': 2}]
        items = defaultdict(int)
        for item in inventory_items:
            if code_item := item.get("code"):
                items[code_item] = item["quantity"]

        # Example result:
        # self.items = {"ash_wood": 2}

        return items

    def total_items(self, inventory_items: dict) -> int:
        return sum(inventory_items.values())

    def count(self, code_item: str) -> int:
        return self.items.get(code_item, 0)
