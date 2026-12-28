# Stack & Queue — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Stack & Queue in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a call centre

*Tests: using the right end, and handling limits.*

Calls are answered in arrival order. When the queue is full, new callers are refused. Find **at least 3** problems.

```python
class CallCentre:
    def __init__(self, limit, waiting=[]):
        self.limit = limit
        self.waiting = waiting

    def call(self, name):
        if len(self.waiting) > self.limit:
            return False
        self.waiting.append(name)
        return True

    def answer(self):
        return self.waiting.pop()

    def position(self, name):
        return self.waiting.index(name)

    def hang_up(self, name):
        for caller in self.waiting:
            if caller == name:
                self.waiting.remove(caller)
```

> Hint: with a limit of 2, make three calls. Answer one. Create a second centre. Let someone who called twice in a row hang up.

---

## Exercise 2 — Refactor recursion and slow queues

*Tests: explicit stacks and `deque`.*

```python
def folder_sizes(folder):                    # {"name": .., "size": .., "children": [..]}
    total = folder["size"]
    for child in folder["children"]:
        total += folder_sizes(child)
    return total

def shortest_path(graph, start, goal):
    paths = [[start]]
    while paths:
        path = paths.pop(0)
        if path[-1] == goal:
            return path
        for neighbour in graph[path[-1]]:
            paths.append(path + [neighbour])
    return None
```

Refactor so that:
1. `folder_sizes` works on a chain of 50,000 nested folders. Use your own stack.
2. `shortest_path` takes items from the front in O(1).
3. It also stops on graphs with cycles when there's no path.

---

## Exercise 3 — Build a ring buffer

*Tests: a bounded queue on a fixed array.*

1. `RingBuffer(capacity)` uses one list of fixed length, never `append` or `pop`.
2. `push(item)` and `pop()` are O(1), and work after wrapping around the end.
3. When full, the behaviour depends on a policy: `"refuse"` raises an error, `"overwrite"` drops the oldest.
4. `len()` works, and looping goes from oldest to newest.
5. Popped slots don't keep the item alive.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Give two LLD uses each for a stack and a queue.
2. Why use `deque` instead of a list for a queue?
3. What does `queue.Queue` give you that `deque` doesn't?
4. A producer is faster than its consumer. What are your options?
