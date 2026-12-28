# Memento — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Memento in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a game save

*Tests: snapshots that aren't really snapshots.*

Loading a save must bring back exactly the saved state, any number of times. Find **at least 3** problems.

```python
class Game:
    def __init__(self):
        self.health = 100
        self.items = []
        self.position = {"x": 0, "y": 0}

    def save(self):
        return {"health": self.health, "items": self.items,
                "position": dict(self.position)}

    def load(self, save):
        self.health = save["health"]
        self.items = save["items"]
        self.position = save["position"]

class SaveSlots:
    def __init__(self):
        self.slots = []

    def add(self, save):
        save["health"] = max(save["health"], 50)
        self.slots.append(save)
```

> Hint: save, pick up an item, then look at the save. Load, move, then load again.

---

## Exercise 2 — Refactor undo that knows too much

*Tests: moving state knowledge to its owner.*

```python
class Canvas:
    def __init__(self):
        self.shapes = []
        self.background = "white"
        self.zoom = 1

class UndoManager:
    def __init__(self, canvas):
        self.canvas = canvas
        self.stack = []

    def checkpoint(self):
        self.stack.append((list(self.canvas.shapes), self.canvas.background))

    def undo(self):
        shapes, background = self.stack.pop()
        self.canvas.shapes = shapes
        self.canvas.background = background
```

`zoom` was added to `Canvas` later, and nobody updated `UndoManager`.

Refactor so that:
1. `Canvas` creates and restores its own snapshots, including `zoom`.
2. `UndoManager` works with any object that has `save()` and `restore()`.
3. Undoing with an empty history does nothing, and the history is limited to 20.

---

## Exercise 3 — Build configuration with rollback

*Tests: the pattern from requirements.*

1. `Config` has `set(key, value)` and `get(key)`. Values may be nested lists or dicts.
2. `commit(message)` stores a version and returns its number, starting at 1.
3. `rollback(number)` restores that version **as a new commit**, so history is never lost.
4. `diff(a, b)` returns the keys that were added, removed and changed.
5. Changing a nested value after a commit must not change that version.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What are the three roles in Memento?
2. Why should the caretaker not look inside a snapshot?
3. When would you choose Command instead for undo?
4. How do you control memory use?
