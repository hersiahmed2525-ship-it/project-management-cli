"""CLI entry point for the Project Management tool."""
import argparse
import logging
import sys
from pathlib import Path

if __package__:
    from .models import User, Project, Task
    from .utils.storage import load_data, save_data
    from .utils.helpers import print_table, validate_email
else:
    # Support running this file directly as well as `python -m`.
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from project_management_cli.models import User, Project, Task
    from project_management_cli.utils.storage import load_data, save_data
    from project_management_cli.utils.helpers import print_table, validate_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("cli")


# ---------- Repository / in-memory state ----------

class AppState:
    """Holds in-memory objects and handles JSON sync."""

    def __init__(self, data_file: Path | None = None):
        self.data_file = data_file
        self.users: list[User] = []
        self.projects: list[Project] = []
        self.tasks: list[Task] = []

    def load(self):
        raw_data = load_data(self.data_file) if self.data_file else load_data()
        self.users = [
            User.from_dict(user_data)
            for user_data in raw_data.get("users", [])
        ]
        self.projects = [
            Project.from_dict(project_data)
            for project_data in raw_data.get("projects", [])
        ]
        self.tasks = [
            Task.from_dict(task_data)
            for task_data in raw_data.get("tasks", [])
        ]

        # Re-link relationships by name (simple and robust for CLI).
        users_by_name = {user.name: user for user in self.users}
        projects_by_title = {project.title: project for project in self.projects}

        projects_data = raw_data.get("projects", [])
        for project in self.projects:
            project_data = next(
                (
                    stored_project
                    for stored_project in projects_data
                    if stored_project.get("title") == project.title
                ),
                None,
            )
            owner_name = project_data.get("owner") if project_data else None
            if owner_name in users_by_name:
                project.owner = users_by_name[owner_name]

        tasks_data = raw_data.get("tasks", [])
        for task in self.tasks:
            task_data = next(
                (
                    stored_task
                    for stored_task in tasks_data
                    if stored_task.get("id") == task.id
                ),
                None,
            )
            if not task_data:
                continue

            project_title = task_data.get("project")
            if project_title in projects_by_title:
                projects_by_title[project_title].add_task(task)

            assignee_name = task_data.get("assigned_to")
            if assignee_name in users_by_name:
                task.assigned_to = users_by_name[assignee_name]

    def save(self):
        data = {
            "users": [user.to_dict() for user in self.users],
            "projects": [project.to_dict() for project in self.projects],
            "tasks": [task.to_dict() for task in self.tasks],
        }
        if self.data_file:
            save_data(data, self.data_file)
        else:
            save_data(data)

    def find_user(self, name: str):
        return next(
            (user for user in self.users if user.name == name),
            None,
        )

    def find_project(self, title: str):
        return next(
            (project for project in self.projects if project.title == title),
            None,
        )

    def find_task(self, task_id: int):
        return next(
            (task for task in self.tasks if task.id == task_id),
            None,
        )


# ---------- Command handlers ----------

def cmd_add_user(args, state: AppState):
    if state.find_user(args.name):
        print(f"❌ User '{args.name}' already exists.")
        return 1
    if args.email and not validate_email(args.email):
        print(f"❌ Invalid email: {args.email}")
        return 1
    user = User(args.name, args.email or "")
    state.users.append(user)
    state.save()
    print(f"✅ Added user: {user}")
    return 0


def cmd_list_users(state: AppState):
    if not state.users:
        print("No users found.")
        return 0
    rows = [
        [user.id, user.name, user.email or "-", len(user.projects)]
        for user in state.users
    ]
    print_table("Users", ["Identifier", "Name", "Email", "Projects"], rows)
    return 0


def cmd_add_project(args, state: AppState):
    owner = state.find_user(args.user)
    if not owner:
        print(f"❌ User '{args.user}' not found.")
        return 1
    if state.find_project(args.title):
        print(f"❌ Project '{args.title}' already exists.")
        return 1
    try:
        project = Project(args.title, args.description or "", args.due_date or "")
    except ValueError as error:
        print(f"❌ {error}")
        return 1
    project.owner = owner  # auto-adds to owner's project list
    state.projects.append(project)
    state.save()
    print(f"✅ Added project: {project}")
    return 0


def cmd_list_projects(args, state: AppState):
    projects = state.projects
    if args.user:
        owner = state.find_user(args.user)
        if not owner:
            print(f"❌ User '{args.user}' not found.")
            return 1
        projects = owner.projects
    if not projects:
        print("No projects found.")
        return 0
    rows = [
        [
            project.id,
            project.title,
            getattr(project.owner, "name", "-"),
            project.due_date or "-",
            len(project.tasks),
            f"{project.progress()}%",
        ]
        for project in projects
    ]
    print_table(
        "Projects",
        ["Identifier", "Title", "Owner", "Due Date", "Tasks", "Progress"],
        rows,
    )
    return 0


def cmd_add_task(args, state: AppState):
    project = state.find_project(args.project)
    if not project:
        print(f"❌ Project '{args.project}' not found.")
        return 1
    assignee = None
    if args.assigned_to:
        assignee = state.find_user(args.assigned_to)
        if not assignee:
            print(f"❌ Assignee '{args.assigned_to}' not found.")
            return 1
    try:
        task = Task(args.title, assigned_to=assignee)
    except ValueError as error:
        print(f"❌ {error}")
        return 1
    project.add_task(task)
    state.tasks.append(task)
    state.save()
    print(f"✅ Added task #{task.id}: {task}")
    return 0


def cmd_complete_task(args, state: AppState):
    task = state.find_task(args.task_id)
    if not task:
        print(f"❌ Task #{args.task_id} not found.")
        return 1
    task.complete()
    state.save()
    print(f"✅ Completed task #{task.id}: {task.title}")
    return 0


def cmd_list_tasks(args, state: AppState):
    if args.project:
        project = state.find_project(args.project)
        if not project:
            print(f"❌ Project '{args.project}' not found.")
            return 1
        tasks = project.tasks
    else:
        tasks = state.tasks
    if not tasks:
        print("No tasks found.")
        return 0
    rows = [
        [
            task.id,
            task.title,
            task.status,
            getattr(task.assigned_to, "name", "-"),
            task.project.title if task.project else "-",
        ]
        for task in tasks
    ]
    print_table(
        "Tasks",
        ["Identifier", "Title", "Status", "Assigned To", "Project"],
        rows,
    )
    return 0


# ---------- Argument parser ----------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pm-cli",
        description="Project Management CLI — manage users, projects, and tasks.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # add-user
    add_user_parser = subparsers.add_parser("add-user", help="Add a new user")
    add_user_parser.add_argument("--name", required=True, help="User's name")
    add_user_parser.add_argument("--email", default="", help="User's email")
    add_user_parser.set_defaults(func=cmd_add_user)

    # list-users
    list_users_parser = subparsers.add_parser("list-users", help="List all users")
    list_users_parser.set_defaults(func=cmd_list_users)

    # add-project
    add_project_parser = subparsers.add_parser(
        "add-project",
        help="Add a project to a user",
    )
    add_project_parser.add_argument("--user", required=True, help="Owner username")
    add_project_parser.add_argument("--title", required=True, help="Project title")
    add_project_parser.add_argument(
        "--description",
        default="",
        help="Project description",
    )
    add_project_parser.add_argument(
        "--due-date",
        default="",
        help="Due date YYYY-MM-DD",
    )
    add_project_parser.set_defaults(func=cmd_add_project)

    # list-projects
    list_projects_parser = subparsers.add_parser("list-projects", help="List projects")
    list_projects_parser.add_argument("--user", help="Filter by owner username")
    list_projects_parser.set_defaults(func=cmd_list_projects)

    # add-task
    add_task_parser = subparsers.add_parser("add-task", help="Add a task to a project")
    add_task_parser.add_argument("--project", required=True, help="Project title")
    add_task_parser.add_argument("--title", required=True, help="Task title")
    add_task_parser.add_argument(
        "--assigned-to",
        dest="assigned_to",
        help="Assignee username",
    )
    add_task_parser.set_defaults(func=cmd_add_task)

    # complete-task
    complete_task_parser = subparsers.add_parser(
        "complete-task",
        help="Mark a task as done",
    )
    complete_task_parser.add_argument(
        "--task-id",
        dest="task_id",
        type=int,
        required=True,
    )
    complete_task_parser.set_defaults(func=cmd_complete_task)

    # list-tasks
    list_tasks_parser = subparsers.add_parser("list-tasks", help="List tasks")
    list_tasks_parser.add_argument("--project", help="Filter by project title")
    list_tasks_parser.set_defaults(func=cmd_list_tasks)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    state = AppState()
    state.load()

    try:
        return args.func(args, state)
    except Exception as error:  # defensive top-level handler
        logger.exception("Unexpected error")
        print(f"❌ Unexpected error: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())