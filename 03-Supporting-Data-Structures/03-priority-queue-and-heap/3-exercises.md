# Priority Queue / Heap — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Priority Queue / Heap in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a print queue

*Tests: the usual heap traps.*

Higher priority numbers print first, and equal priorities print in arrival order. Find **at least 3** problems.

```python
import heapq

class Job:
    def __init__(self, name):
        self.name = name

class PrintQueue:
    def __init__(self):
        self.heap = []

    def add(self, job, priority):
        heapq.heappush(self.heap, (priority, job))

    def next(self):
        return self.heap.pop()[1]

    def raise_priority(self, job, priority):
        for i, (_, existing) in enumerate(self.heap):
            if existing is job:
                self.heap[i] = (priority, job)
```

> Hint: add priorities 1, 5, 3 and see what comes out. Add two jobs with the same priority.

---

## Exercise 2 — Refactor repeated sorting

*Tests: choosing a heap.*

```python
class Leaderboard:
    def __init__(self):
        self.scores = []

    def add(self, name, score):
        self.scores.append((score, name))
        self.scores.sort(reverse=True)

    def top(self, k):
        return self.scores[:k]

def merge_logs(logs):                       # each log is already sorted
    result = []
    for log in logs:
        result.extend(log)
    result.sort()
    return result
```

Refactor so that:
1. `Leaderboard(k)` keeps only the best `k` scores, and `add` is O(log k).
2. `top()` returns them, best first. Equal scores: the earlier one ranks higher.
3. `merge_logs` returns a generator that holds only one line per log in memory. Don't use `heapq.merge`.

---

## Exercise 3 — Build a cancellable task queue

*Tests: lazy deletion.*

1. `add(task, priority)` adds a task name; a lower number is more urgent. Adding an existing task changes its priority.
2. `cancel(task)` removes it, and raises `KeyError` if it's unknown.
3. `pop()` returns the most urgent task that hasn't been cancelled, with ties in the order they were added.
4. `len()` counts only live tasks.
5. `add`, `cancel` and `pop` must not search the whole heap.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What does a heap guarantee, and what doesn't it?
2. How do you get a max-heap in Python?
3. Why put a counter in the tuple?
4. How would you find the 100 largest numbers in a huge file?
