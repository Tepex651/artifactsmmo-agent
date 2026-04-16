from typing import Literal

COOKING_WORKSHOP = (1, 1)
WOODCUTTING_WORKSHOP = (-2, -3)
MINING_WORKSHOP = (1, 5)


GATHER_ITEM_MAP = {
    # WOOD ###
    "ash_wood": (-1, 0),
    "spruce_wood": (2, 6),
    "birch_wood": (3, 5),
    # FISH ###
    "gudgeon": (4, 2),
    "shrimp": (5, 2),
    "salmon": (-2, -4),
    "trout": (7, 12),
    "bass": (6, 12),
    "sunflower": (2, 2),
    # ORE ###
    "copper_ore": (2, 0),
    "iron_ore": (1, 7),
    "coal": (1, 6),
    "glowstem": (1, 10),
    "strange_rocks": (9, 11),
    "nettle": (7, 14),
}

CRAFT_ITEM_MAP = {
    "spruce_plank": WOODCUTTING_WORKSHOP,
    "ash_plank": WOODCUTTING_WORKSHOP,
    "hardwood_plank": WOODCUTTING_WORKSHOP,
    "dead_wood_plank": WOODCUTTING_WORKSHOP,
    "copper_bar": MINING_WORKSHOP,
    "iron_bar": MINING_WORKSHOP,
    "steel_bar": MINING_WORKSHOP,
    "sapphire": MINING_WORKSHOP,
    "small_health_potion": (2, 3),
    "earth_boost_potion": (2, 3),
    "air_boost_potion": (2, 3),
    "fire_boost_potion": (2, 3),
    "water_boost_potion": (2, 3),
    "cooked_shrimp": COOKING_WORKSHOP,
    "cooked_gudgeon": COOKING_WORKSHOP,
    "cooked_chicken": COOKING_WORKSHOP,
    "cooked_beef": COOKING_WORKSHOP,
    "fried_eggs": COOKING_WORKSHOP,
    "cheese": COOKING_WORKSHOP,
    "cooked_trout": COOKING_WORKSHOP,
    "cooked_salmon": COOKING_WORKSHOP,
}

KILL_TARGET_MAP = {
    "chicken": (0, 1),
    "cow": (0, 2),
    "red_slime": (1, -1),
    "blue_slime": (2, -1),
    "green_slime": (0, -1),
    "yellow_slime": (4, -1),
    "king_slime": (3, -1),
    "wolf": (-2, 1),
    "sheep": (5, 12),
    "mushmush": (5, 3),
    "flying_snake": (5, 4),
    "hellhound": (1, 14),
    "imp": (0, 12),
    "pig": (-3, -3),
    "goblin": (6, -2),
    "goblin_wolfrider": (6, -4),
    "owlbear": (10, 1),
    "ogre": (8, -2),
    "spider": (-3, 12),
}

BANK_LOCATION = (4, 1)
BANK_LOCATION_2 = (4, 13)
TASK_MASTER_LOCATION_MAP = {
    "items": (4, 13),
    "monsters": (1, 2),
}


def _get_location(mapper: dict[str, tuple[int, int]], key: str):
    try:
        return mapper[key]
    except KeyError as e:
        raise ValueError(f"Unknown key '{key}'") from e


def get_task_master_location(task_type: Literal["items", "monsters"]) -> tuple[int, int]:
    return _get_location(TASK_MASTER_LOCATION_MAP, task_type)


def get_kill_target_location(target_code: str) -> tuple[int, int]:
    return _get_location(KILL_TARGET_MAP, target_code)


def get_gather_items_location(item_code: str) -> tuple[int, int]:
    return _get_location(GATHER_ITEM_MAP, item_code)


def get_craft_location(craft_item_code: str) -> tuple[int, int]:
    return _get_location(CRAFT_ITEM_MAP, craft_item_code)
