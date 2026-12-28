# Decorator — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Decorator in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in function decorators

*Tests: the details that make decorators safe to use.*

Find **at least 4** problems across the two decorators.

```python
def cached(func):
    store = {}
    def wrapper(*args, **kwargs):
        if args not in store:
            store[args] = func(*args, **kwargs)
        return store[args]
    return wrapper

def retry(func):
    def wrapper(*args):
        for _ in range(3):
            try:
                func(*args)
                return
            except Exception:
                pass
    return wrapper

@cached
def price(item, currency="INR"):
    """Look up a price."""
    return f"{item}-{currency}"

@retry
def divide(a, b):
    return a / b
```

> Hint: call `price("pen", currency="USD")` after `price("pen")`. Print `divide(6, 3)`, then `divide(1, 0)`. Look at `price.__name__`.

---

## Exercise 2 — Refactor a class with feature flags

*Tests: turning flags into layers.*

```python
class TextStore:
    def __init__(self, compress=False, encrypt=False, log=None):
        self.compress, self.encrypt, self.log = compress, encrypt, log
        self.data = {}

    def write(self, key, text):
        if self.log is not None:
            self.log.append(f"write {key}")
        if self.compress:
            text = text.replace("  ", " ")
        if self.encrypt:
            text = text[::-1]
        self.data[key] = text

    def read(self, key):
        text = self.data[key]
        if self.encrypt:
            text = text[::-1]
        return text
```

Refactor so that:
1. The base store only stores.
2. Compression, "encryption" and logging are separate decorators with the same interface.
3. Any combination and order works, and `read()` undoes what `write()` did, where possible.

---

## Exercise 3 — Build a coffee shop

*Tests: the classic interview version.*

1. A `Beverage` interface with `cost()` and `description()`.
2. `Espresso` (120) and `Tea` (60).
3. Add-ons `Milk` (+20), `Caramel` (+35) and `ExtraShot` (+50), usable on any beverage and more than once.
4. `description()` reads like `"Espresso + Milk + Milk"`.
5. A `HappyHour` layer takes 20% off everything inside it. Show that its position in the stack changes the price.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. How does Decorator avoid a class explosion?
2. How is the GoF pattern different from Python's `@decorator`?
3. Why use `functools.wraps`?
4. Decorator and Proxy look the same. What's the difference?
