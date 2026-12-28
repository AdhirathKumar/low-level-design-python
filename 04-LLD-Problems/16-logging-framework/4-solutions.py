"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import json
import re
import threading
from collections.abc import Callable
from dataclasses import dataclass, replace
from enum import IntEnum


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Levels are compared as text: "error" < "info" is true alphabetically,
#      so errors are thrown away. LEVELS is never used. Use an IntEnum.
#   2. handlers is a class attribute, shared by all loggers.
#   3. A handler that raises stops the others, and crashes the app.
#   4. The text is built before the level is checked: wasted work.
#   5. No lock, so lines from several threads can mix.
# ---------------------------------------------------------------------------
class Level(IntEnum):
    DEBUG = 1
    INFO = 2
    ERROR = 3


class Logger:
    def __init__(self, name: str, level: Level = Level.INFO) -> None:
        self._name = name
        self._level = level
        self._handlers: list[Callable[[str], None]] = []
        self._lock = threading.Lock()
        self.failures = 0

    def add_handler(self, handler: Callable[[str], None]) -> None:
        self._handlers.append(handler)

    def log(self, level: Level, message: str) -> None:
        if level < self._level:
            return
        text = f"[{self._name}] {level.name.lower()}: {message}"
        with self._lock:
            for handler in self._handlers:
                try:
                    handler(text)
                except Exception:
                    self.failures += 1


# ---------------------------------------------------------------------------
# Exercise 2: process once, then hand to each destination
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Entry:
    level: Level
    message: str


SECRET = re.compile(r"(password|token)=\S+")


def hide_secrets(entry: Entry) -> Entry:
    return replace(entry, message=SECRET.sub(r"\1=***", entry.message))


def as_text(entry: Entry) -> str:
    return f"{entry.level.name} {entry.message}"


def as_json(entry: Entry) -> str:
    return json.dumps({"level": entry.level.name.lower(), "message": entry.message})


@dataclass(frozen=True)
class Destination:
    write: Callable[[str], None]
    minimum: Level = Level.DEBUG
    format: Callable[[Entry], str] = as_text


class LogPipeline:
    def __init__(self, processors: list[Callable[[Entry], Entry]], destinations: list[Destination]) -> None:
        self._processors = processors
        self._destinations = destinations

    def log(self, level: Level, message: str) -> None:
        entry = Entry(level, message)
        for process in self._processors:
            entry = process(entry)
        for destination in self._destinations:
            if entry.level >= destination.minimum:
                destination.write(destination.format(entry))


# ---------------------------------------------------------------------------
# Exercise 3: rotating log
# ---------------------------------------------------------------------------
class RotatingLog:
    def __init__(self, storage: dict[str, bytes], name: str, max_bytes: int, keep: int) -> None:
        self._storage = storage
        self._name = name
        self._max_bytes = max_bytes
        self._keep = keep
        self._lock = threading.Lock()

    def write(self, line: str) -> None:
        data = (line + "\n").encode("utf-8")
        with self._lock:
            current = self._storage.get(self._name, b"")
            if current and len(current) + len(data) > self._max_bytes:
                self._rotate()
                current = b""
            self._storage[self._name] = current + data

    def _rotate(self) -> None:
        """The caller must hold the lock. Goes from the oldest to the newest."""
        self._storage.pop(self._file(self._keep), None)
        for number in range(self._keep - 1, -1, -1):
            if self._file(number) in self._storage:
                self._storage[self._file(number + 1)] = self._storage.pop(self._file(number))

    def _file(self, number: int) -> str:
        return self._name if number == 0 else f"{self._name}.{number}"


def main() -> None:
    print("Exercise 1: a logger that logs errors")
    lines: list[str] = []

    def broken(text: str) -> None:
        raise OSError("disk full")

    log = Logger("app")
    log.add_handler(broken)
    log.add_handler(lines.append)
    log.log(Level.ERROR, "failed")
    log.log(Level.DEBUG, "hidden")
    assert lines == ["[app] error: failed"] and log.failures == 1
    print(f"  {lines}")

    print("\nExercise 2: a pipeline")
    file, alerts = [], []
    pipeline = LogPipeline(
        [hide_secrets], [Destination(file.append), Destination(alerts.append, Level.ERROR, as_json)]
    )
    pipeline.log(Level.DEBUG, "login password=abc123 ok")
    pipeline.log(Level.ERROR, "bad token=xyz")
    print(f"  file:   {file}\n  alerts: {alerts}")
    assert file == ["DEBUG login password=*** ok", "ERROR bad token=***"] and len(alerts) == 1

    print("\nExercise 3: rotation")
    storage: dict[str, bytes] = {}
    rotating = RotatingLog(storage, "app.log", max_bytes=10, keep=2)
    for line in ("aaaa", "bbbb", "cccc", "a line longer than ten", "\u00e9\u00e9\u00e9\u00e9", "ee"):
        rotating.write(line)
    for name in sorted(storage):
        print(f"  {name}: {len(storage[name])} bytes, {len(storage[name].splitlines())} line(s)")
    assert storage["app.log.2"] == b"a line longer than ten\n" and len(storage) == 3

    storage = {}
    shared = RotatingLog(storage, "app.log", max_bytes=200, keep=100)
    threads = [
        threading.Thread(target=lambda n=n: [shared.write(f"thread-{n} line-{i}") for i in range(100)])
        for n in range(4)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    written = b"".join(storage.values()).decode().splitlines()
    assert len(written) == len(set(written)) == 400
    print(f"  4 threads: {len(written)} lines in {len(storage)} files")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. From log.info to the file?
   The logger checks its level and creates a record. The record goes to the
   logger's handlers and then up to those of its parents. Each handler checks
   its own level and filters, formats the record, takes its lock and writes.

2. Why two levels?
   The logger's level saves work: records nobody wants aren't created. The
   handler's level selects per destination: everything to the file, only
   errors to the pager.

3. How do you keep it fast?
   Check the level first, format late, and give slow destinations a queue
   with a background thread. The queue is limited; when it's full, I drop
   low levels and count them rather than block the app.

4. Which patterns?
   Strategy for formatters, Chain of Responsibility up the logger tree,
   Decorator for the asynchronous handler, a factory with one instance per
   name in the manager, and Template Method in the handler base class.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
