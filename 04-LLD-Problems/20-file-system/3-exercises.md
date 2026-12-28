# File System — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick File System in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a path-based file system

*Tests: treating paths as text.*

This version stores everything in one dict from full path to content. Folders have the content `None`. Find **at least 4** problems.

```python
class FileSystem:
    def __init__(self):
        self.items = {"/": None}

    def mkdir(self, path):
        self.items[path] = None

    def write(self, path, text):
        self.items[path] = text

    def list(self, path):
        return [p for p in self.items if p.startswith(path) and p != path]

    def delete(self, path):
        del self.items[path]

    def move(self, source, target):
        for p in list(self.items):
            if p.startswith(source):
                self.items[p.replace(source, target)] = self.items.pop(p)

    def size(self, path):
        return sum(len(t) for p, t in self.items.items() if p.startswith(path))
```

> Hint: create `/a`, `/ab` and `/a/x/y`, and list `/a`. Delete `/a`. Move `/a` to `/b` when there's a file `/a/data/a`. Write to `/nowhere/file`. Ask for the size of `/`.

---

## Exercise 2 — Refactor a search function

*Tests: conditions as objects.*

```python
def search(files, name=None, ext=None, min_size=None, max_size=None, newer=None, owner=None):
    result = []
    for f in files:              # {"name", "size", "day", "owner"}
        if name is not None and name.lower() not in f["name"].lower():
            continue
        if ext is not None and not f["name"].endswith(ext):
            continue
        if min_size is not None and f["size"] < min_size:
            continue
        if max_size is not None and f["size"] > max_size:
            continue
        if newer is not None and f["day"] <= newer:
            continue
        if owner is not None and f["owner"] != owner:
            continue
        result.append(f)
    return result
```

Refactor so that:
1. Conditions are objects that work with `&`, `|` and `~`. The function can only do "and".
2. A condition can be created from text such as `"ext:.log size>100 -owner:ravi"`. A space means "and", a minus means "not".
3. Mistakes in the text give a helpful error.
4. Results can be sorted and limited, separately from the conditions.

---

## Exercise 3 — Build folders with storage limits

*Tests: values that pass up the tree.*

1. `Folder(name, limit=None)` and `File(name, size)`. Each folder stores its total size, so `folder.size` is O(1).
2. Adding, resizing and removing pass the difference up to all the parents.
3. If **any** folder on the way up would go over its limit, nothing changes, and the error names that folder.
4. `move(node, target)` checks the limits, but only counts the folders that are really getting more. Moving inside a full folder must work.
5. `check(root)` calculates all sizes again and compares them. Use it in a test with 500 random operations.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Which pattern is at the heart of a file system, and what does it give you?
2. What can go wrong with `move`?
3. Calculate folder sizes on demand, or store them?
4. How would you add permissions?
