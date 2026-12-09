"""Exclusive lock for kanban markdown (same process + cross-process)."""
from __future__ import annotations

from shared.file_lock import exclusive_file_lock
import threading
from contextlib import contextmanager
from pathlib import Path

_thread_locks: dict[str, threading.Lock] = {}


def _key(path: Path) -> str:
    return str(path.resolve())


@contextmanager
def kanban_transaction(path: Path):
    """One load→mutate→save must run inside this (parallel tool calls / cron / sync)."""
    key = _key(path)
    tlock = _thread_locks.setdefault(key, threading.Lock())
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_name(path.name + ".lock")
    with tlock:
        with open(lock_path, "a+", encoding="utf-8") as lf:
            with exclusive_file_lock(lf):
                yield
