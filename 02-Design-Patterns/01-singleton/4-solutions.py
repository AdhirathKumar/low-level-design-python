"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import threading
import time
from enum import IntEnum


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. __init__ runs on every call, so in_use is emptied and connections are
#      lost track of.
#   2. For the same reason, a later call with another size changes the size
#      for everyone, silently.
#   3. No lock: two threads can both see None and create two pools.
# ---------------------------------------------------------------------------
class ConnectionPool:
    _instance = None
    _lock = threading.Lock()
    size: int
    in_use: list[object]

    def __new__(cls, size: int) -> "ConnectionPool":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    time.sleep(0.01)
                    pool = super().__new__(cls)
                    pool.size = size
                    pool.in_use = []
                    cls._instance = pool
        if cls._instance.size != size:
            raise ValueError(f"pool already exists with size {cls._instance.size}")
        return cls._instance

    def acquire(self) -> object:
        with self._lock:
            if len(self.in_use) == self.size:
                raise RuntimeError("no free connections")
            self.in_use.append(object())
            return self.in_use[-1]


# ---------------------------------------------------------------------------
# Exercise 2: an ordinary class, shared by passing it in
# ---------------------------------------------------------------------------
class Database:
    def __init__(self) -> None:
        self.users: dict[str, bool] = {}


class UserService:
    def __init__(self, database: Database) -> None:
        self._database = database

    def register(self, name: str) -> None:
        if name in self._database.users:
            raise ValueError("taken")
        self._database.users[name] = True


def build_app() -> tuple[UserService, UserService]:
    """The one place that creates the shared database."""
    database = Database()
    return UserService(database), UserService(database)


# ---------------------------------------------------------------------------
# Exercise 3: application logger
# ---------------------------------------------------------------------------
class Level(IntEnum):
    DEBUG = 1
    INFO = 2
    ERROR = 3


class AppLogger:
    _instance = None
    _create_lock = threading.Lock()
    _level: Level
    _lines: list[tuple[Level, str]]
    _write_lock: threading.Lock

    def __new__(cls) -> "AppLogger":
        if cls._instance is None:
            with cls._create_lock:
                if cls._instance is None:
                    logger = super().__new__(cls)
                    logger._level = Level.DEBUG
                    logger._lines = []
                    logger._write_lock = threading.Lock()
                    cls._instance = logger
        return cls._instance

    def set_level(self, level: Level) -> None:
        self._level = level

    def log(self, level: Level, message: str) -> None:
        if level >= self._level:
            with self._write_lock:
                self._lines.append((level, message))

    @property
    def lines(self) -> tuple[tuple[Level, str], ...]:
        with self._write_lock:
            return tuple(self._lines)


class Orders:
    def place(self) -> None:
        AppLogger().log(Level.INFO, "order placed")


class Payments:
    def fail(self) -> None:
        AppLogger().log(Level.ERROR, "payment failed")


def main() -> None:
    print("Exercise 1: one pool that keeps its connections")
    pools: list[ConnectionPool] = []
    threads = [threading.Thread(target=lambda: pools.append(ConnectionPool(2))) for _ in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(set(map(id, pools))) == 1
    ConnectionPool(2).acquire()
    assert len(ConnectionPool(2).in_use) == 1
    try:
        ConnectionPool(5)
    except ValueError as error:
        print(f"  ConnectionPool(5): blocked ({error})")

    print("\nExercise 2: shared in the app, fresh in tests")
    signup, admin = build_app()
    signup.register("asha")
    try:
        admin.register("asha")
    except ValueError as error:
        print(f"  same database: {error}")
    UserService(Database()).register("asha")
    print("  a fresh database has no 'asha' yet")

    print("\nExercise 3: one logger, shared history")
    AppLogger().set_level(Level.INFO)
    AppLogger().log(Level.DEBUG, "hidden")
    Orders().place()
    Payments().fail()
    assert [message for _, message in AppLogger().lines] == ["order placed", "payment failed"]
    print(f"  {[(level.name, message) for level, message in AppLogger().lines]}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. The simplest singleton in Python?
   A module-level object. Python runs a module once and caches it, so every
   import gets the same object. An @lru_cache factory function is the lazy
   version of the same idea.

2. Double-checked locking?
   The first check avoids taking the lock once the instance exists. The
   second check, inside the lock, covers a thread that waited while another
   one created the instance. Without it, that thread would create a second.

3. Why an anti-pattern?
   It's global state. Classes that use it hide a dependency, and tests can
   affect each other. Creating one object at startup and injecting it keeps
   the single instance without those problems.

4. Four worker processes?
   Four, one per process, since processes don't share memory. Anything that
   must be shared across workers, such as a rate-limit counter, belongs in
   Redis or a database.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
