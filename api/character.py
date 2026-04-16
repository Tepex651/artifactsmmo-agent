import httpx

from api.base import BaseAPI


class CharacterAPI(BaseAPI):
    def __init__(self, client: httpx.AsyncClient, hero_name: str):
        super().__init__(client, hero_name)
        self.prefix = "/characters"

    def get_character(self, name: str):
        return self.get(name)
