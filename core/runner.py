import asyncio
import logging
from collections.abc import Callable

from core.logger import setup_logging
from core.session import get_session
from core.settings import settings
from models.hero import Hero

logger = logging.getLogger("runner")


async def _run_task_safe(task_fn: Callable, hero: Hero):
    try:
        await task_fn(hero)
    except Exception as e:
        logger.exception(f"[{hero.name}] task crashed: {e}")


async def _run_all(assignments):
    tasks = []

    async with get_session() as session:
        for name, task_fn in assignments:
            try:
                hero = await Hero.create_hero(name, session)
            except Exception as e:
                logger.exception(f"[{name}] failed to initialize: {e}")
                continue

            tasks.append(_run_task_safe(task_fn, hero))

        await asyncio.gather(*tasks)


def run(assignments):
    try:
        setup_logging(settings.log_level)
        asyncio.run(_run_all(assignments))
    except KeyboardInterrupt:
        logger.info("Stopping...")
