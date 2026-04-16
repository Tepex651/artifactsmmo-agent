import httpx

from api.base import BaseAPI


class ItemAPI(BaseAPI):
    def __init__(self, client: httpx.AsyncClient, hero_name: str):
        super().__init__(client, hero_name)
        self.prefix = "/items"

    def get_item(self, code: str):
        return self.get(code)
