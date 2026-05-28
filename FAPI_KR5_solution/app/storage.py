from itertools import count
from threading import Lock
from typing import Any

_tasks: dict[int, dict[str, Any]] = {}
_id_seq = count(start=1)
_lock = Lock()

def next_task_id() -> int:
    with _lock:
        return next(_id_seq)

def get_tasks_storage() -> dict[int, dict[str, Any]]:
    return _tasks

def clear_storage() -> None:
    global _id_seq
    with _lock:
        _tasks.clear()
        _id_seq = count(start=1)
