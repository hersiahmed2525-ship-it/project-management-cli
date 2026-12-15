"""Task class (belongs to a Project, may be assigned to a User)."""


class Task:
    """A unit of work within a project."""

    _id_counter = 0
    VALID_STATUSES = {"pending", "in-progress", "done"}

    def __init__(self, title: str, status: str = "pending", assigned_to=None):
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty")
        if status not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}")
        Task._id_counter += 1
        self._id = Task._id_counter
        self._title = title.strip()
        self._status = status
        self._assigned_to = assigned_to  # str or User
        self._project = None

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
            raise ValueError("Task title cannot be empty")
        self._title = value.strip()

    @property
    def status(self) -> str:
        return self._status

    @status.setter
    def status(self, value: str):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}")
        self._status = value

    @property
    def assigned_to(self):
        return self._assigned_to

    @assigned_to.setter
    def assigned_to(self, value):
        self._assigned_to = value

    @property
    def project(self):
        return self._project

    @project.setter
    def project(self, value):
        self._project = value

    def complete(self) -> None:
        self._status = "done"

    def __str__(self) -> str:
        assignee = getattr(self._assigned_to, "name", self._assigned_to) or "Unassigned"
        return f"[{self._status}] {self._title} (assigned: {assignee})"

    def __repr__(self) -> str:
        return (f"Task(id={self._id}, title={self._title!r}, "
                f"status={self._status!r})")

    def to_dict(self) -> dict:
        return {
            "id": self._id,
            "title": self._title,
            "status": self._status,
            "assigned_to": getattr(self._assigned_to, "name", self._assigned_to),
            "project": self._project.title if self._project else None,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        obj = cls(
            data.get("title", "Untitled"),
            data.get("status", "pending"),
            data.get("assigned_to"),
        )
        obj._id = data.get("id", obj._id)
        return obj