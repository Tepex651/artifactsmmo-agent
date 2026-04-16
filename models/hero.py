import logging
from dataclasses import dataclass

import httpx

from api.provider import APIProvider
from models.inventory import Inventory
from models.tasks import Task


@dataclass
class Health:
    maximum: int
    current: int

    @property
    def is_full(self):
        return self.maximum == self.current

    def update(self, maximum: int, current: int):
        self.maximum = maximum
        self.current = current

    @property
    def icon(self):
        ratio = self.current / self.maximum
        if ratio > 0.6:
            return "💚"
        elif ratio > 0.3:
            return "💛"
        return "💔"


@dataclass
class Position:
    x: int
    y: int

    def update(self, x: int, y: int):
        self.x = x
        self.y = y


class Hero:
    def __init__(
        self,
        name: str,
        health: Health,
        task: Task,
        inventory: Inventory,
        position: Position,
        api_provider: APIProvider,
    ):
        self.name = name

        self.logger = logging.getLogger(name)

        self.health = health
        self.pos = position
        self.task = task
        self.inventory = inventory

        self.api = api_provider

    @classmethod
    async def create_hero(cls, name: str, client: httpx.AsyncClient):
        api = APIProvider(
            hero_name=name,
            http_client=client,
        )

        data = (await api.char.get_character(name))["data"]

        health = Health(maximum=data["max_hp"], current=data["hp"])

        task = Task(
            task_code=data["task"],
            task_type=data["task_type"],
            task_progress=data["task_progress"],
            task_total=data["task_total"],
        )
        inventory = Inventory(data["inventory"], data["inventory_max_items"])

        position = Position(x=data["x"], y=data["y"])

        return cls(
            name=name,
            health=health,
            task=task,
            inventory=inventory,
            position=position,
            api_provider=api,
        )

    async def move(self, x: int, y: int):
        if self.pos.x == x and self.pos.y == y:
            self.logger.debug(f"🧍 Already here {x, y}...")
            return

        last_pos = (self.pos.x, self.pos.y)
        self.logger.info(f"🏃 Start move {last_pos} --> {(x, y)}")

        resp = await self.api.action.move(x, y)
        self._refresh_state_from_response(resp["data"]["character"])
        # self.logger.info("🏃 Finished move")

        return resp

    async def attack(self):
        self.logger.debug("⚔️ Attacking...")

        resp = await self.api.action.attack()
        char_data = [char for char in resp["data"]["characters"] if char["name"] == self.name]
        char_data = char_data[0]
        changes = self._refresh_state_from_response(char_data)

        fight_result = resp["data"].get("fight", {}).get("result", "unknown")

        hp_change = changes.get("hp")

        self.logger.info(
            "⚔️ %s | HP: %s→%s (%+d)",
            fight_result.capitalize(),
            hp_change[0],
            hp_change[1],
            hp_change[1] - hp_change[0],
        )

        return resp

    async def gather(self):
        self.logger.info("⛏️ Start gathering....")

        resp = await self.api.action.gather()
        self._refresh_state_from_response(resp["data"]["character"])
        new_items = resp["data"]["details"]["items"]
        self.logger.info(f"⛏️ Gathered | {new_items}")

        return resp

    async def craft(self, code: str, count: int = 1):
        self.logger.info(f"⚒️ Creating {count} of {code}...")

        resp = await self.api.action.craft(code=code, count=count)
        self._refresh_state_from_response(resp["data"]["character"])
        self.logger.info(f"⚒️ Created | {resp['data']['details']['items']}")

        return resp

    async def rest(self):
        if self.health.is_full:
            self.logger.info("HP is full. Skipping rest...")
            return

        self.logger.info("🛌 Rest...")

        resp = await self.api.action.rest()
        changes = self._refresh_state_from_response(resp["data"]["character"])

        hp_change = changes.get("hp")

        self.logger.info(
            "🛌 Rested | HP: %s-->%s (%+d)",
            hp_change[0],
            hp_change[1],
            hp_change[1] - hp_change[0],
        )

        return resp

    async def deposit_bank_item_all(self, exclude_code_set: set | None = None):
        if self.inventory.is_empty:
            self.logger.info("🏦 Inventory is empty. Skipping deposit to Bank...")
            return

        if exclude_code_set:
            body = [
                {"code": code, "quantity": self.inventory.items[code]}
                for code in self.inventory.items.keys()
                if code not in exclude_code_set
            ]
        else:
            body = [{"code": code, "quantity": self.inventory.items[code]} for code in self.inventory.items.keys()]

        self.logger.info(f"🏦 Deposit All items to Bank | {body}, exclude_code_set={exclude_code_set}")
        resp = await self.api.action.deposit_bank_items(body)
        self._refresh_state_from_response(resp["data"]["character"])

        # self.logger.info("🏦 Deposit items to Bank DONE")

        return resp

    async def withdraw_bank_items(self, items_count: dict):
        body = [{"code": item_code, "quantity": item_count} for item_code, item_count in items_count.items()]

        self.logger.info(f"🏦 Withdraw items from Bank: {body}")
        resp = await self.api.action.withdraw_bank_items(body)
        self._refresh_state_from_response(resp["data"]["character"])

        # self.logger.info("🏦 Withdraw items from Bank DONE")

        return resp

    async def task_trade(self, item_code: str, item_count: int):
        self.logger.info(f"📜 Selling {item_count} of {item_code}")

        resp = await self.api.action.task_trade(item_code, item_count)
        sold_items = resp["data"]["trade"]
        self._refresh_state_from_response(resp["data"]["character"])

        self.logger.info(f"📜 Sold {sold_items}")

        return resp

    async def task_trade_all(self):
        self.logger.info(f"📜 Selling all items ({self.task.type}) neccesary for task")
        inv_count = self.inventory.count(self.task.code)
        trade_count = min(self.task.left, inv_count)
        resp = await self.api.action.task_trade(self.task.code, trade_count)
        sold_items = resp["data"]["trade"]
        self._refresh_state_from_response(resp["data"]["character"])

        self.logger.info(f"📜 Sold {sold_items}")

        return resp

    async def task_complete(self):
        self.logger.info(f"📜 Complete task {self.task.code} of type {self.task.type}")

        resp = await self.api.action.task_complete()
        self._refresh_state_from_response(resp["data"]["character"])

        self.logger.info(f"📜 Completed task. Rewards: {resp['data']['rewards']}")

        return resp

    async def task_accept(self):
        self.logger.info("📜 Accepting new task")

        resp = await self.api.action.task_new()
        self._refresh_state_from_response(resp["data"]["character"])

        self.logger.info("📜 Accepted new task %s to kill %s", self.task.type, self.task.code)

        return resp

    def _refresh_state_from_response(self, char_data: dict) -> dict:
        changes = {}

        # HP
        old_hp = self.health.current
        self.health.update(maximum=char_data["max_hp"], current=char_data["hp"])
        if self.health.current != old_hp:
            changes["hp"] = (old_hp, self.health.current)

        # Inventory
        old_inv = self.inventory.total_items
        self.inventory.update_from_data_response(char_data["inventory"])
        if self.inventory.total_items != old_inv:
            changes["inventory"] = (old_inv, self.inventory.total_items)

        # Position
        old_pos = (self.pos.x, self.pos.y)
        self.pos.update(x=char_data["x"], y=char_data["y"])
        if (self.pos.x, self.pos.y) != old_pos:
            changes["pos"] = (old_pos, (self.pos.x, self.pos.y))

        # Task
        self.task.update(
            task_code=char_data["task"],
            task_type=char_data["task_type"],
            task_progress=char_data["task_progress"],
            task_total=char_data["task_total"],
        )

        return changes
