"""Project class (1:N with Task, N:1 with User)."""
from datetime import datetime


class Project:
    """A project containing tasks, owned by a user."""

    _id_counter = 0

    def __init__(self, title: str, description: str = "",
                 due_date: str = "", owner=None):
        if not title or not title.strip():
            raise ValueError("Project title cannot be empty")
        Project._id_counter += 1
        self._id = Project._id_counter
        self._title = title.strip()
        self._description = description or ""
        self._due_date = due_date or ""
        self._owner = owner
        self._tasks: list = []

    # ---- Properties ----
    @property
    def id(self) -> int:
        return self._id

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str):
        if not value or not value.strip():
            raise ValueError("Project title cannot be empty")
        self._title = value.strip()

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str):
        self._description = value or ""

    @property
    def due_date(self) -> str:
        return self._due_date

    @due_date.setter
    def due_date(self, value: str):
        value = value or ""
        if value:
            try:
                datetime.strptime(value, "%Y-%m-%d")
            except ValueError:
                raise ValueError("due_date must be YYYY-MM-DD")
        self._due_date = value

    @property
    def owner(self):
        return self._owner

    @owner.setter
    def owner(self, user):
        self._owner = user
        if user is not None and self not in user.projects:
            user.add_project(self)

    @property
    def tasks(self) -> list:
        return self._tasks

    # ---- Task management ----
    def add_task(self, task) -> None:
        if task not in self._tasks:
            self._tasks.append(task)
            task.project = self

    def remove_task(self, task) -> None:
        if task in self._tasks:
            self._tasks.remove(task)

    def progress(self) -> float:
        if not self._tasks:
            return 0.0
        done = sum(1 for t in self._tasks if t.status == "done")
        return round(done / len(self._tasks) * 100, 1)

    # ---- Dunder ----
    def __str__(self) -> str:
        owner = getattr(self._owner, "name", "None")
        return f"{self._title} (owner: {owner}, tasks: {len(self._tasks)})"

    def __repr__(self) -> str:
        return (f"Project(id={self._id}, title={self._title!r}, "
                f"tasks={len(self._tasks)})")

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "title": self._title,
            "description": self._description,
            "due_date": self._due_date,
            "owner": getattr(self._owner, "name", self._owner),
            "tasks": [t.title for t in self._tasks],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Project":
        obj = cls(
            data.get("title", "Untitled"),
            data.get("description", ""),
            data.get("due_date", ""),
        )
        obj._id = data.get("id", obj._id)
        return obj