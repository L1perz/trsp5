from app.schemas import Task


class TaskStorage:
    def __init__(self) -> None:
        self.tasks: dict[int, Task] = {}
        self.next_id = 1

    def clear(self) -> None:
        self.tasks.clear()
        self.next_id = 1

    def create(self, task_data, owner_id: int) -> Task:
        task = Task(id=self.next_id, owner_id=owner_id, **task_data.model_dump())
        self.tasks[task.id] = task
        self.next_id += 1
        return task

    def get(self, task_id: int) -> Task | None:
        return self.tasks.get(task_id)

    def delete(self, task_id: int) -> bool:
        return self.tasks.pop(task_id, None) is not None

    def all(self) -> list[Task]:
        return list(self.tasks.values())


storage = TaskStorage()
