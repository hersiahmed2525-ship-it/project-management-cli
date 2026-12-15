"""User class extending Person (1:N with Project)."""
from .person import Person


class User(Person):
    """A user who owns projects."""

    def __init__(self, name: str, email: str = ""):
        super().__init__(name, email)
        self._projects: list = []  # list[Project] — no hard import to avoid cycles

    @property
    def projects(self) -> list:
        return self._projects

    def add_project(self, project) -> None:
        if project not in self._projects:
            self._projects.append(project)
            if getattr(project, "owner", None) is not self:
                project.owner = self

    def remove_project(self, project) -> None:
        if project in self._projects:
            self._projects.remove(project)

    def __str__(self) -> str:
        return f"User {super().__str__()} ({len(self._projects)} project(s))"

    def __repr__(self) -> str:
        return f"User(id={self._id}, name={self._name!r}, projects={len(self._projects)})"

    def to_dict(self) -> dict:
        d = super().to_dict()
        d["projects"] = [p.title for p in self._projects]
        return d

    @classmethod
    def from_dict(cls, data: dict) -> "User":
        obj = cls(data.get("name", ""), data.get("email", ""))
        obj._id = data.get("id", obj._id)
        return obj