"""Logging Framework in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import io
import json
import queue
import sys
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from enum import IntEnum


class Level(IntEnum):
    DEBUG = 10
    INFO = 20
    WARNING = 30
    ERROR = 40


@dataclass(frozen=True)
class Record:
    time: float
    level: Level
    logger: str
    message: str


Formatter = Callable[[Record], str]
Filter = Callable[[Record], bool]


def text_format(record: Record) -> str:
    return f"{record.time:05.1f} {record.level.name:<7} {record.logger}: {record.message}"


def json_format(record: Record) -> str:
    return json.dumps({"t": record.time, "level": record.level.name, "msg": record.message})


class Handler(ABC):
    def __init__(self, level: Level = Level.DEBUG, formatter: Formatter = text_format) -> None:
        self._level = level
        self._formatter = formatter
        self._filters: list[Filter] = []
        self._lock = threading.Lock()

    def add_filter(self, condition: Filter) -> None:
        self._filters.append(condition)

    def handle(self, record: Record) -> None:
        if record.level < self._level or not all(accepts(record) for accepts in self._filters):
            return
        try:
            with self._lock:
                self.write(self._formatter(record))
        except Exception as error:  # logging must never break the app
            print(f"  [logging failed: {error}]", file=sys.stderr)

    @abstractmethod
    def write(self, line: str) -> None: ...

    def close(self) -> None:
        """Finish outstanding work."""


class StreamHandler(Handler):
    def __init__(self, stream: io.TextIOBase, **options: object) -> None:
        super().__init__(**options)
        self._stream = stream

    def write(self, line: str) -> None:
        self._stream.write(line + "\n")


class AsyncHandler(Handler):
    """Wraps a slow handler. The app only puts records into a queue."""

    def __init__(self, inner: Handler, capacity: int = 1000) -> None:
        super().__init__()
        self._inner = inner
        self._queue: queue.Queue[Record | None] = queue.Queue(capacity)
        self.dropped = 0
        self._thread = threading.Thread(target=self._work, daemon=True)
        self._thread.start()

    def handle(self, record: Record) -> None:
        try:
            self._queue.put_nowait(record)
        except queue.Full:  # better to lose a line than to block the app
            with self._lock:
                self.dropped += 1

    def _work(self) -> None:
        while (record := self._queue.get()) is not None:
            self._inner.handle(record)

    def write(self, line: str) -> None:
        raise NotImplementedError("the inner handler writes")

    def close(self) -> None:
        self._queue.put(None)  # after everything that's already waiting
        self._thread.join()
        self._inner.close()


class Logger:
    def __init__(self, name: str, parent: "Logger | None", clock: Callable[[], float]) -> None:
        self.name = name
        self._parent = parent
        self._clock = clock
        self._level: Level | None = None  # None: use the parent's
        self._handlers: list[Handler] = []

    def set_level(self, level: Level) -> None:
        self._level = level

    def add_handler(self, handler: Handler) -> None:
        self._handlers.append(handler)

    @property
    def effective_level(self) -> Level:
        if self._level is not None:
            return self._level
        return self._parent.effective_level if self._parent else Level.INFO

    def log(self, level: Level, message: str, *args: object) -> None:
        if level < self.effective_level:
            return  # early exit: the text isn't even built
        record = Record(self._clock(), level, self.name, message.format(*args) if args else message)
        logger: Logger | None = self
        while logger is not None:  # up the tree, every handler gets a turn
            for handler in logger._handlers:
                handler.handle(record)
            logger = logger._parent

    def debug(self, message: str, *args: object) -> None:
        self.log(Level.DEBUG, message, *args)

    def info(self, message: str, *args: object) -> None:
        self.log(Level.INFO, message, *args)

    def error(self, message: str, *args: object) -> None:
        self.log(Level.ERROR, message, *args)


class LogManager:
    """One logger per name. 'app.db' is a child of 'app'."""

    def __init__(self, clock: Callable[[], float]) -> None:
        self._clock = clock
        self.root = Logger("root", None, clock)
        self._loggers: dict[str, Logger] = {}
        self._lock = threading.RLock()  # get() calls itself for the parent

    def get(self, name: str) -> Logger:
        with self._lock:
            if name not in self._loggers:
                parent_name = name.rpartition(".")[0]
                parent = self.get(parent_name) if parent_name else self.root
                self._loggers[name] = Logger(name, parent, self._clock)
            return self._loggers[name]


def main() -> None:
    seconds = iter(range(1000))
    manager = LogManager(clock=lambda: float(next(seconds)))
    console, errors = io.StringIO(), io.StringIO()
    manager.root.add_handler(StreamHandler(console))
    manager.root.add_handler(StreamHandler(errors, level=Level.ERROR, formatter=json_format))

    print("Demo 1: one setup at the root, levels per part of the app")
    manager.get("app.db").set_level(Level.DEBUG)
    manager.get("app.db").debug("query took {} ms", 12)
    manager.get("app.web").debug("not shown: the root's level is INFO")
    manager.get("app.web").error("payment failed")
    print("  console:\n    " + console.getvalue().strip().replace("\n", "\n    "))
    print(f"  errors: {errors.getvalue().strip()}")

    print("\nDemo 2: a filter")
    quiet = io.StringIO()
    handler = StreamHandler(quiet)
    handler.add_filter(lambda record: "health" not in record.message)
    manager.get("app.web").add_handler(handler)
    manager.get("app.web").info("GET /health")
    manager.get("app.web").info("GET /orders")
    print(f"  {quiet.getvalue().strip()}")

    print("\nDemo 3: 4 threads, a queue, and nothing lost at shutdown")
    output = io.StringIO()
    background = AsyncHandler(StreamHandler(output))
    worker_log = manager.get("worker")
    worker_log.add_handler(background)
    threads = [
        threading.Thread(target=lambda: [worker_log.info("step {}", n) for n in range(50)]) for _ in range(4)
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    background.close()
    print(f"  {len(output.getvalue().splitlines())} lines written, {background.dropped} dropped")


if __name__ == "__main__":
    main()
