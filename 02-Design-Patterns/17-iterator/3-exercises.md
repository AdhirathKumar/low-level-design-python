# Iterator — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Iterator in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a number range

*Tests: iterator state in the wrong place.*

`Range(1, 3)` should give 1, 2, 3 every time you loop, including in nested loops. Find **at least 3** problems.

```python
class Range:
    def __init__(self, start, end):
        self.current = start
        self.end = end

    def __iter__(self):
        return self

    def __next__(self):
        if self.current >= self.end:
            return None
        value = self.current
        self.current += 1
        return value
```

> Hint: use `itertools.islice(Range(1, 3), 10)` so that the loop can't run forever. Then loop over one object twice.

---

## Exercise 2 — Refactor paging code out of the callers

*Tests: hiding how data is fetched.*

```python
def fetch_page(number):                       # pretend: an API call
    pages = {1: ["a", "b"], 2: ["c", "d"], 3: ["e"]}
    return pages.get(number, [])

def count_items():
    total, page = 0, 1
    while True:
        items = fetch_page(page)
        if not items:
            return total
        total += len(items)
        page += 1

def find_item(wanted):
    page = 1
    while True:
        items = fetch_page(page)
        if not items:
            return False
        if wanted in items:
            return True
        page += 1
```

Refactor so that:
1. The paging loop exists once, in a class that callers loop over.
2. `count_items` and `find_item` become one-liners.
3. Finding `"a"` fetches only page 1. Prove it by recording the fetched pages.

---

## Exercise 3 — Build a binary tree with three walks

*Tests: several iterators over one structure.*

1. `Tree.insert(value)` builds a binary search tree and ignores duplicates.
2. `for value in tree` goes through the values in sorted order.
3. `tree.breadth_first()` goes level by level.
4. `tree.descending()` goes in reverse order **without** building a list.
5. `len(tree)` works, and `value in tree` uses the tree's structure rather than checking every value.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What's the difference between an iterable and an iterator?
2. What does `yield` do?
3. Why use an iterator instead of returning a list?
4. What goes wrong if you change a list while looping over it?
