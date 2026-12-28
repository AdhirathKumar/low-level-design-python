# Priority Queue / Heap

**Phase 3 · Week 5 — Data Structures for LLD** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A priority queue always gives you the most important item next, not the oldest.** A **heap** is how it's built: adding and removing take O(log n), and looking at the top is O(1).

## Start from what you know: a hospital waiting room

People don't go in arrival order; the most urgent goes first. New patients arrive all the time, so sorting everyone again after each arrival would be wasteful.

## Step 1 — `heapq` works on a normal list

```python
import heapq

heap: list[int] = []
for n in (5, 1, 8):
    heapq.heappush(heap, n)

heapq.heappop(heap)      # 1: always the smallest
heap[0]                  # 5: look without removing
```

It's a **min-heap**: the smallest comes first. For the largest first, push negative numbers: `heappush(heap, -n)`.

## Step 2 — Priorities with data

```python
heapq.heappush(heap, (2, "email"))
heapq.heappush(heap, (1, "pager"))
heapq.heappop(heap)      # (1, 'pager')
```

Tuples compare by the first element, then the second. That's a trap: with equal priorities, Python compares the *data*. If the data can't be compared, it crashes. Add a counter in between:

```python
import itertools

counter = itertools.count()
heapq.heappush(heap, (priority, next(counter), task))
```

The counter never repeats, so `task` is never compared. It also keeps **arrival order** among equal priorities.

## Step 3 — Wrap it in a class

```python
class PriorityQueue:
    def __init__(self):
        self._heap = []
        self._counter = itertools.count()

    def push(self, item, priority: int) -> None:
        heapq.heappush(self._heap, (priority, next(self._counter), item))

    def pop(self):
        return heapq.heappop(self._heap)[-1]
```

## Compared with other options

| | Add | Take the smallest |
|---|---|---|
| Heap | O(log n) | O(log n) |
| Sorted list with `bisect.insort` | O(n) | O(1) from the right end |
| Unsorted list with `min()` | O(1) | O(n) |

**Check the core:** close this file and write a priority queue that keeps arrival order for equal priorities.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### How a heap works

It's a binary tree stored in a list, where every parent is at most as large as its children. The children of index `i` are at `2i + 1` and `2i + 2`. Adding puts the item at the end and swaps it **up**; removing the top moves the last item there and swaps it **down**. The list isn't sorted; only the top is guaranteed.

### Top K

To find the 10 largest of a million items, keep a **min-heap of size 10**. Push each item, and pop the smallest when there are more than 10. That's O(n log k), and memory for only k items. `heapq.nlargest(10, items)` does it for you.

### Cancelling or changing priority

A heap can't find an item in the middle. The usual trick is **lazy deletion**: mark the entry as cancelled, and skip it when it reaches the top.

### Threads

`heapq` isn't thread-safe on its own. Use `queue.PriorityQueue`, or hold a lock.

### Common mistakes

- Expecting the list to be sorted when you print it.
- Forgetting the counter, so equal priorities crash.
- Changing an item's priority while it's in the heap.

### In interviews

- Uses: job schedulers, elevator requests, nearest driver, top-K autocomplete, simplifying debts in Splitwise, merging sorted lists.
- Say the complexity when you choose it.

### FastAPI connection

Scheduled jobs and "leaderboard" endpoints need this. In production it's usually a Redis sorted set.

## Self-check

- [ ] Can I explain why the counter is needed?
- [ ] Can I explain how to find the top K with little memory?
- [ ] Can I say how to cancel an item in a heap?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a print queue
2. Refactor repeated sorting
3. Build a cancellable task queue
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
