import httpx

from core.settings import settings


def get_session() -> httpx.AsyncClient:
    header = {
        "Accept": "application/json",
        "Content-Type": "application/json",
        "Authorization": f"Bearer {settings.token}",
    }
    timeout = httpx.Timeout(
        connect=settings.timeout_connect,
        read=settings.timeout_read,
        write=settings.timeout_write,
        pool=settings.timeout_pool,
    )

    session = httpx.AsyncClient(
        base_url=settings.base_url,
        headers=header,
        timeout=timeout,
        follow_redirects=True,
    )

    return session
