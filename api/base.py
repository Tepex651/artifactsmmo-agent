import asyncio
import logging
from typing import Any

import httpx

from core.settings import settings


class BaseAPI:
    MAX_RETRIES = settings.retry_count
    RETRY_DELAY = settings.retry_delay

    def __init__(self, client: httpx.AsyncClient, hero_name: str):
        self.client = client
        self.hero_name = hero_name
        self.prefix = ""

        self.logger = logging.getLogger(hero_name)

    def _url(self, endpoint: str) -> str:
        endpoint = endpoint.lstrip("/")
        return f"{self.prefix}/{endpoint}" if endpoint else self.prefix

    async def get(self, endpoint: str = "", **kwargs) -> dict:
        return await self._request("GET", endpoint, **kwargs)

    async def post(self, endpoint: str = "", json: dict | None = None, **kwargs) -> dict:
        response = await self._request("POST", endpoint, json=json, **kwargs)
        if data := response.get("data"):
            cooldown = data["cooldown"]["remaining_seconds"]
            await self._wait_cooldown(cooldown)

        return response

    async def _request(self, method: str, endpoint: str, **kwargs) -> dict:
        url = self._url(endpoint)
        for attempt in range(self.MAX_RETRIES):
            try:
                resp = await self.client.request(method, url, **kwargs)
                resp.raise_for_status()
                resp = resp.json()
                resp = self._validate_response(resp)
                return resp

            except httpx.HTTPStatusError as e:
                try:
                    error = e.response.json().get("error", {})
                    code = error.get("code")
                    msg = error.get("message") or str(e)
                    self.logger.warning(f"API Error [{code}] {msg} | {url}")
                    # if cooldown
                    if int(code) == 499:
                        cooldown = self._extract_cooldown_from_message(msg)
                        await self._wait_cooldown(cooldown)
                        continue

                except Exception:  # noqa: BLE001
                    self.logger.warning(f"API request failed: {e} | {url}")
                raise

            except httpx.RequestError as e:
                if attempt == self.MAX_RETRIES - 1:
                    self.logger.error(f"Request failed after retries: {e}")
                    raise
                await asyncio.sleep(self.RETRY_DELAY * (2**attempt))

        raise RuntimeError(f"Request to {url} failed after {self.MAX_RETRIES} retries")

    def _validate_response(self, response: Any) -> dict:
        if not isinstance(response, dict):
            raise ValueError("Unknown format of response")

        return response

    def _extract_cooldown_from_message(self, message: str) -> int:
        import math
        import re

        match = re.search(r"(\d+(\.\d+)?)", message)
        if not match:
            return 0

        return math.ceil(float(match.group(1)))

    async def _wait_cooldown(self, cooldown: int) -> None:
        self.logger.info(f"⏳ Waiting cooldown: {cooldown} sec")
        await asyncio.sleep(cooldown)
