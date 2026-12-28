# Prototype — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Prototype in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a document template

*Tests: what gets shared after a copy.*

Each new document should be independent of the template and of other documents. Find **at least 3** problems.

```python
import copy
import itertools

_ids = itertools.count(1)

class Document:
    def __init__(self, title, sections):
        self.id = next(_ids)
        self.title = title
        self.sections = sections

    def clone(self):
        return copy.copy(self)

class Templates:
    def __init__(self):
        self._items = {}

    def add(self, key, document):
        self._items[key] = document

    def new(self, key, title=None):
        document = self._items[key]
        if title is not None:
            document = document.clone()
            document.title = title
        return document
```

> Hint: add a section to one document and look at the next one. Compare ids. Then call `new("invoice")` without a title.

---

## Exercise 2 — Refactor slow, repeated setup

*Tests: spotting where a prototype helps.*

```python
class Board:
    loads = 0

    def __init__(self):
        Board.loads += 1                       # pretend: reads a file, takes 2 seconds
        self.cells = [["." for _ in range(3)] for _ in range(3)]

def try_moves(moves):
    results = []
    for row, col in moves:
        board = Board()
        board.cells[row][col] = "X"
        results.append(board)
    return results
```

Refactor so that:
1. Trying any number of moves loads the board once.
2. Each result still has its own cells.
3. The copying logic lives in `Board`, not in `try_moves`.

---

## Exercise 3 — Build a server preset library

*Tests: a registry with selective copying.*

1. `ServerConfig(name, cpu, tags, client)`: `tags` is a list, and `client` is a shared API client that **must not** be copied.
2. `clone(**changes)` returns an independent copy with changes applied, e.g. `clone(name="web-2", cpu=8)`. An unknown field raises an error.
3. `Presets` has `save(key, config)` and `create(key, **changes)`. Changing a config after saving it must not affect the preset.
4. All clones share the same `client` object.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What's the difference between shallow and deep copy?
2. When is Prototype better than calling the constructor?
3. What shouldn't be copied when you clone an object?
4. Why store clones in the registry, and hand out clones too?
