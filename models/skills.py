class Skill:
    def __init__(self, name: str, level: int, xp: int, max_xp: int):
        self.name = name
        self.level = level
        self.xp = xp
        self.max_xp = max_xp

    def update(self, level: int, xp: int, max_xp: int):
        self.level = level
        self.xp = xp
        self.max_xp = max_xp
