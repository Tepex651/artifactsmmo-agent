import os
from dataclasses import dataclass
from typing import Literal


@dataclass
class Settings:
    token: str = os.environ["TOKEN"]

    timeout: int = int(os.environ.get("TIMEOUT", 30))
    retry_count: int = int(os.environ.get("RETRY_COUNT", 5))
    retry_delay: float = float(os.environ.get("RETRY_DELAY", 0.5))

    timeout_connect: float = float(os.environ.get("TIMEOUT_CONNECT", 5.0))
    timeout_read: float = float(os.environ.get("TIMEOUT_READ", 15.0))
    timeout_write: float = float(os.environ.get("TIMEOUT_WRITE", 5.0))
    timeout_pool: float = float(os.environ.get("TIMEOUT_POOL", 5.0))

    base_url: str = os.environ.get("BASE_URL", "https://api.artifactsmmo.com")

    log_level: Literal["DEBUG", "INFO"] = "INFO"


settings = Settings()
