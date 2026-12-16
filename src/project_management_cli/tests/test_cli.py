"""CLI handler tests using a temporary data file."""
import json
from pathlib import Path
import pytest
from ..main import AppState, cmd_add_user, cmd_add_project, cmd_add_task, cmd_complete_task


class _Args:
    """Simple namespace replacement for argparse output."""
    def __init__(self, **kw):
        self.__dict__.update(kw)


@pytest.fixture
def state(tmp_path):
    s = AppState(data_file=tmp_path / "data.json")
    s.load()
    return s


def test_add_user(state, capsys):
    rc = cmd_add_user(_Args(name="Alex", email="alex@example.com"), state)
    assert rc == 0
    assert state.find_user("Alex") is not None
    assert "Added user" in capsys.readouterr().out


def test_add_user_duplicate(state):
    cmd_add_user(_Args(name="Alex", email=""), state)
    rc = cmd_add_user(_Args(name="Alex", email=""), state)
    assert rc == 1


def test_add_project_requires_user(state):
    rc = cmd_add_project(_Args(user="Ghost", title="P", description="", due_date=""), state)
    assert rc == 1


def test_full_flow_persists(state, tmp_path):
    cmd_add_user(_Args(name="Alex", email="alex@example.com"), state)
    cmd_add_project(_Args(user="Alex", title="CLI", description="", due_date=""), state)
    cmd_add_task(_Args(project="CLI", title="Do X", assigned_to="Alex"), state)
    task = state.tasks[0]
    cmd_complete_task(_Args(task_id=task.id), state)

    # reload from disk
    raw = json.loads((tmp_path / "data.json").read_text())
    assert raw["users"][0]["name"] == "Alex"
    assert raw["projects"][0]["title"] == "CLI"
    assert raw["tasks"][0]["status"] == "done"


def test_storage_recovers_from_corrupt_file(tmp_path, capsys):
    p = tmp_path / "data.json"
    p.write_text("{ not valid json")
    s = AppState(data_file=p)
    s.load()
    assert s.users == [] and s.projects == [] and s.tasks == []