class Task:
    def __init__(self, task_code: str, task_type: str, task_progress: int, task_total: int):
        self.code = task_code
        self.type = task_type
        self.progress = task_progress
        self.total = task_total

    def update(self, task_code: str, task_type: str, task_progress: int, task_total: int):
        self.code = task_code
        self.type = task_type
        self.progress = task_progress
        self.total = task_total

    @property
    def is_complete(self) -> bool:
        return self.progress >= self.total

    @property
    def left(self) -> int:
        return self.total - self.progress

    @property
    def icon(self) -> str:
        return "📜"
