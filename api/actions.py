import httpx

from api.base import BaseAPI


class ActionAPI(BaseAPI):
    def __init__(self, client: httpx.AsyncClient, hero_name: str):
        super().__init__(client, hero_name)
        self.prefix = f"/my/{hero_name}/action"

    async def move(self, x: int, y: int):
        return await self.post("/move", {"x": x, "y": y})

    async def attack(self):
        return await self.post("/fight", {"participants": []})

    async def gather(self):
        return await self.post("/gathering", {})

    async def craft(self, code: str, count: int = 1):
        return await self.post("/crafting", {"code": code, "quantity": count})

    async def rest(self):
        return await self.post("/rest", {})

    async def deposit_bank_items(self, items: list[dict]):
        return await self.post("/bank/deposit/item", items)

    async def withdraw_bank_items(self, items: list[dict]):
        return await self.post("/bank/withdraw/item", items)

    async def get_new_task(self):
        return await self.post("/task/new", {})

    async def task_trade(self, code: str, count: int = 1):
        return await self.post("/task/trade", {"code": code, "quantity": count})

    async def task_complete(self):
        return await self.post("/task/complete", {})

    async def task_new(self):
        return await self.post("/task/new", {})
