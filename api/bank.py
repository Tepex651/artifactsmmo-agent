import httpx

from api.base import BaseAPI


class BankAPI(BaseAPI):
    def __init__(self, client: httpx.AsyncClient, hero_name: str):
        super().__init__(client, hero_name)
        self.prefix = "/my/bank"

    async def get_items(self, item_code: str | None = None, page: int | None = 1, size: int | None = 50):
        """Fetch all items in your bank."""

        params = {
            "page": page,
            "size": size,
        }

        if item_code is not None:
            params["item_code"] = int(item_code)

        return await self.get("/items", params=params)
