# Singleton

**Phase 2 · Week 2 — Creational Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Singleton: a class has exactly one instance, and everyone shares it.** Typical uses are configuration, a logger, or a database connection pool.

## Start from what you know: `get_settings()`

```python
from functools import lru_cache

@lru_cache
def get_settings() -> Settings:
    return Settings()

get_settings() is get_settings()      # True: same object every time
```

If you've followed the FastAPI docs, you've already written a singleton. Settings are read once, and the whole app shares them.

## Step 1 — The Pythonic way: a module

```python
# config.py
class Config:
    def __init__(self):
        self.debug = False

config = Config()
```

Python runs a module once and caches it, so every `from config import config` gets the same object. For most real code, this is all you need.

## Step 2 — The textbook way: `__new__`

Interviewers often want the class itself to guarantee it:

```python
class Config:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.debug = False      # set up here, once
        return cls._instance

Config() is Config()                         # True
```

Why not set `debug` in `__init__`? Because **`__init__` runs on every `Config()` call**, even when `__new__` returns the existing object. It would reset your settings each time.

## Step 3 — Make it thread-safe

Two threads can both see `_instance is None` and create two objects. Use a lock:

```python
import threading

class Config:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:            # fast path: no lock once it exists
            with cls._lock:
                if cls._instance is None:    # check again: another thread may have won
                    instance = super().__new__(cls)
                    instance.debug = False
                    cls._instance = instance # publish only when fully set up
        return cls._instance
```

This is **double-checked locking**, a favourite follow-up question.

## When to use it

| Good fit | Poor fit |
|---|---|
| Something that's expensive or must be shared: pool, config, logger | "I need to reach this object from anywhere" |
| Exactly one makes sense for the whole process | You might want two later, or a fresh one per test |

**Check the core:** close this file and write the `__new__` version, then explain the `__init__` trap.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### The metaclass version

```python
class SingletonMeta(type):
    _instances = {}

    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super().__call__(*args, **kwargs)
        return cls._instances[cls]

class Logger(metaclass=SingletonMeta):
    def __init__(self):                      # runs only once
        self.lines = []
```

`Logger()` calls the metaclass's `__call__`, which skips `__init__` for later calls. It's reusable for many classes, and each class gets its own instance.

### Why people call it an anti-pattern

- **Hidden dependencies.** A method that calls `Config()` inside doesn't show that it needs config.
- **Tests affect each other,** because state survives from one test to the next.
- **Harder to change** when you need a second instance.

The usual answer: create one object at startup and **pass it in**. You get a single instance without the global access.

### Common mistakes

- Setting state in `__init__` when using `__new__`.
- Forgetting that it's one instance **per process**. Four Uvicorn workers have four singletons.

### In interviews

- Offer the module-level version first, then show `__new__` with a lock.
- Mention the testing drawback before they ask.

### FastAPI connection

`@lru_cache` on a dependency gives you a shared object that tests can still replace with `app.dependency_overrides`. That avoids most of the drawbacks.

## Self-check

- [ ] Can I write a thread-safe singleton from memory?
- [ ] Can I explain why `__init__` is a trap here?
- [ ] Can I give two drawbacks and a better alternative?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a connection pool
2. Refactor away from a singleton
3. Build an application logger
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
