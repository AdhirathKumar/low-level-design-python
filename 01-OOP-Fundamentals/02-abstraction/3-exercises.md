# Abstraction — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Abstraction in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a storage interface

*Tests: recognizing broken and leaky abstractions.*

The goal: any `Storage` can be swapped for another without changing `ReportService`. Find **at least 4** problems.

```python
from abc import abstractmethod

class Storage:
    @abstractmethod
    def save(self, name, data):
        ...

class S3Storage(Storage):
    def __init__(self):
        self.bucket = {}

    def save(self, name, data, region):
        self.bucket[(region, name)] = data

class DiskStorage(Storage):
    def __init__(self):
        self.files = {}

    def write(self, name, data):
        self.files[name] = data

class ReportService:
    def __init__(self, storage):
        self.storage = storage

    def publish(self, name, data):
        if isinstance(self.storage, S3Storage):
            self.storage.save(name, data, "ap-south-1")
        else:
            self.storage.save(name, data)
```

> Hint: create a `Storage()` directly, then publish a report through `DiskStorage` and look for it.

---

## Exercise 2 — Refactor a function that knows too much

*Tests: pulling an interface out of existing code.*

```python
def notify(channel, user, message):
    if channel == "email":
        return f"SMTP to {user['email']}: {message}"
    elif channel == "sms":
        return f"SMS to {user['phone']}: {message[:20]}"
    else:
        raise ValueError(f"unknown channel {channel}")
```

Refactor so that:
1. Each channel is its own class behind a common interface.
2. Adding WhatsApp needs a new class and **no edits** to existing classes.
3. The 20-character SMS limit is known only to the SMS class.
4. `notify("email", user, "hi")` still works and returns the same text.

---

## Exercise 3 — Build a key-value cache with swappable backends

*Tests: designing an interface from requirements.*

1. A `CacheBackend` interface with `get(key)`, `set(key, value)` and `delete(key)`. `get` returns `None` when the key is missing.
2. `MemoryBackend` stores values in a `dict`.
3. `LoggingBackend` wraps **any** other backend and records each call in a list, then passes it on.
4. `UserService(backend, load_user)` has `get_user(user_id)`: return the cached user, or call `load_user` and cache the result.
5. Show that `load_user` runs once for two calls, and that `UserService` works unchanged with `LoggingBackend(MemoryBackend())`.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What's the difference between abstraction and encapsulation?
2. When would you use `Protocol` instead of `ABC`?
3. What is a leaky abstraction? Give an example.
4. When is adding an interface a mistake?
