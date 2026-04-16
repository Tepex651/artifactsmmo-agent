import httpx

from api.actions import ActionAPI
from api.bank import BankAPI
from api.character import CharacterAPI
from api.items import ItemAPI


class APIProvider:
    def __init__(self, hero_name: str, http_client: httpx.AsyncClient) -> None:
        self.action = ActionAPI(client=http_client, hero_name=hero_name)
        self.char = CharacterAPI(client=http_client, hero_name=hero_name)
        self.item = ItemAPI(client=http_client, hero_name=hero_name)
        self.bank = BankAPI(client=http_client, hero_name=hero_name)
