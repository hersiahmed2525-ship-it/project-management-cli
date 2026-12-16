"""JSON persistence layer with robust error handling."""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_FILE = DATA_DIR / "data.json"


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def load_data(path: Path = DATA_FILE) -> dict:
    """Load the JSON data file. Returns empty schema if missing/corrupt."""
    empty = {"users": [], "projects": [], "tasks": []}
    _ensure_data_dir()
    if not path.exists():
        logger.info("Data file not found at %s; using empty dataset.", path)
        return empty
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            logger.warning("Malformed root JSON; resetting.")
            return empty
        for key in ("users", "projects", "tasks"):
            data.setdefault(key, [])
        return data
    except (json.JSONDecodeError, OSError) as e:
        logger.error("Failed to load data (%s); starting fresh.", e)
        return empty


def save_data(data: dict, path: Path = DATA_FILE) -> None:
    """Persist the data dictionary as pretty-printed JSON."""
    _ensure_data_dir()
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        logger.info("Saved data to %s", path)
    except OSError as e:
        logger.error("Failed to save data: %s", e)
        raise