from dataclasses import asdict, dataclass  # Generate model helpers.
from pathlib import Path  # Handle file paths portably.
import json  # Encode and decode JSON.

@dataclass  # Generate an initializer and equality.
class Task:  # Model one task.
    title: str  # Required task name.
    done: bool = False  # Default to incomplete.

class TaskFileError(Exception):  # Provide a useful domain exception.
    pass  # No extra behavior needed.

def save_task(path: Path, task: Task) -> None:  # Accept a typed path and task.
    try:  # Catch filesystem errors.
        path.write_text(json.dumps(asdict(task)), encoding='utf-8')  # Serialize.
    except OSError as exc:  # Handle write failures.
        raise TaskFileError(f'Cannot save {path}') from exc  # Preserve cause.

def load_task(path: Path) -> Task:  # Return a typed Task.
    try:  # Handle missing files and invalid JSON.
        return Task(**json.loads(path.read_text(encoding='utf-8')))  # Deserialize.
    except (OSError, ValueError, TypeError) as exc:  # Catch expected failures.
        raise TaskFileError(f'Cannot load {path}') from exc  # Preserve cause.
