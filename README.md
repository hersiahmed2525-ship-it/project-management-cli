# Project Management CLI
A modular Python CLI for managing **users**, **projects**, and **tasks** with JSON persistence, OOP design, and full pytest coverage.
## Setup
```bash
git clone <your-repo-url>
cd project-management-cli
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
## CLI Command Reference
```bash
# Users
python main.py add-user --name "Alex" --email alex@example.com
python main.py list-users
# Projects
python main.py add-project --user "Alex" --title "CLI Tool" \
    --description "A project tracker" --due-date 2025-12-31
python main.py list-projects
python main.py list-projects --user "Alex"
# Tasks
python main.py add-task --project "CLI Tool" --title "Implement add-task" \
    --assigned-to "Alex"
python main.py list-tasks --project "CLI Tool"
python main.py complete-task --task-id 1
```
## Features
- **OOP design**: `Person` → `User` inheritance, `@property`/setters, class-level ID counters, `__str__`/`__repr__`.
- **Relationships**: User → Projects (1:N), Project → Tasks (1:N), Task ↔ User assignee (N:1).
- **Persistence**: `utils/storage.py` with `load_data()`/`save_data()`, resilient to missing/malformed JSON.
- **CLI**: `argparse` subcommands with help messages and defensive error handling.
- **Formatting**: `rich` tables for listing output.
- **Logging**: `logging` module across modules.
- **Tests**: `pytest` covering models, CLI handlers, and persistence round-trips.
## Project Structure
```
main.py                 # CLI entry point
models/                 # Domain classes
utils/storage.py        # JSON persistence
utils/helpers.py        # Validation + formatting
data/data.json          # Persisted store
tests/                  # pytest suites
```
## Running Tests
```bash
pytest -v
```