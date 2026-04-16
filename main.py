from core.runner import run
from models.hero import Hero
from models.locations import BANK_LOCATION, get_kill_target_location, get_task_master_location


async def monsters_task_loop(hero: Hero):
    task_type = "monsters"

    # Accept task if none active
    if not hero.task.code:
        await hero.move(*get_task_master_location(task_type))
        await hero.task_accept()

    # Move to target
    await hero.move(*get_kill_target_location(hero.task.code))

    # Combat loop
    while not hero.task.is_complete:
        # take a rest if health is not full
        if not hero.health.is_full:
            await hero.rest()

        # deposit all items if inventory is full
        if hero.inventory.is_full:
            await hero.move(*BANK_LOCATION)
            await hero.deposit_bank_item_all()
            await hero.move(*get_kill_target_location(hero.task.code))

        await hero.attack()

    # Return and complete task
    await hero.move(*get_task_master_location(task_type))
    await hero.task_complete()


def main():
    run([("Minner", monsters_task_loop), ("Woood", monsters_task_loop)])


if __name__ == "__main__":
    main()
