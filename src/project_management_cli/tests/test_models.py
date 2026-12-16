"""Unit tests for models."""
import pytest
from ..models import Person, User, Project, Task


def test_person_requires_name():
    with pytest.raises(ValueError):
        Person("", "a@b.com")


def test_person_setter_validation():
    p = Person("Alex")
    p.name = "Bob"
    assert p.name == "Bob"
    with pytest.raises(ValueError):
        p.name = "   "
    with pytest.raises(ValueError):
        p.email = "not-an-email"


def test_user_inherits_person():
    u = User("Alex", "alex@example.com")
    assert isinstance(u, Person)
    assert str(u).startswith("User Alex")


def test_user_project_relationship():
    u = User("Alex", "alex@example.com")
    p = Project("CLI Tool")
    p.owner = u
    assert p in u.projects
    assert p.owner is u


def test_task_status_validation():
    t = Task("Do thing")
    assert t.status == "pending"
    t.status = "in-progress"
    assert t.status == "in-progress"
    with pytest.raises(ValueError):
        t.status = "bogus"


def test_task_complete():
    t = Task("Do thing")
    t.complete()
    assert t.status == "done"


def test_project_progress():
    p = Project("CLI Tool")
    t1 = Task("A"); t1.complete()
    t2 = Task("B")
    p.add_task(t1); p.add_task(t2)
    assert p.progress() == 50.0


def test_project_due_date_validation():
    p = Project("CLI Tool")
    p.due_date = "2025-12-31"
    assert p.due_date == "2025-12-31"
    with pytest.raises(ValueError):
        p.due_date = "31-12-2025"


def test_to_dict_roundtrip():
    u = User("Alex", "alex@example.com")
    d = u.to_dict()
    u2 = User.from_dict(d)
    assert u2.name == u.name and u2.email == u.email