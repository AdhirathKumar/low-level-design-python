# Singleton — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Singleton in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a connection pool

*Tests: the classic singleton mistakes.*

There should be one pool per process, and its connections must survive. Find **at least 3** problems.

```python
import time

class ConnectionPool:
    _instance = None

    def __new__(cls, size):
        if cls._instance is None:
            time.sleep(0.01)            # pretend: opening the pool is slow
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, size):
        self.size = size
        self.in_use = []

    def acquire(self):
        self.in_use.append(object())
        return self.in_use[-1]
```

> Hint: acquire a connection, then call `ConnectionPool(5)` somewhere else. Then create the first pool from several threads at once.

---

## Exercise 2 — Refactor away from a singleton

*Tests: removing hidden dependencies.*

```python
class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.users = {}
        return cls._instance

class UserService:
    def register(self, name):
        db = Database()
        if name in db.users:
            raise ValueError("taken")
        db.users[name] = True
```

Refactor so that:
1. `UserService` shows in its constructor that it needs a database.
2. Two tests can each use a fresh database.
3. The app still shares one database, created in one place.

---

## Exercise 3 — Build an application logger

*Tests: writing a thread-safe singleton from requirements.*

1. `AppLogger()` always returns the same object, even when first called from many threads.
2. `log(level, message)` stores a `(level, message)` pair. Setup runs only once.
3. `set_level(level)` ignores messages below that level: `DEBUG < INFO < ERROR`.
4. `lines` can be read but not changed from outside.
5. Two unrelated classes can log and see one shared history.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What's the simplest singleton in Python?
2. Explain double-checked locking. Why check twice?
3. Why is Singleton sometimes called an anti-pattern?
4. Your API runs with four worker processes. How many instances exist?
