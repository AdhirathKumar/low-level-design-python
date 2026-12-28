# Stack & Queue

**Phase 3 · Week 5 — Data Structures for LLD** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

- **Stack:** last in, first out. Like a pile of plates.
- **Queue:** first in, first out. Like a line at a shop.

Both limit what you can do on purpose. The limit makes the code easier to reason about.

## Start from what you know

You've used both: the **call stack** in every traceback, and a **job queue** such as Celery or SQS.

## Step 1 — A stack is a list

```python
stack: list[str] = []
stack.append("a")
stack.append("b")
stack.pop()              # 'b': the newest
stack[-1]                # 'a': look without removing
```

`append` and `pop` work at the end of the list, so both are O(1).

## Step 2 — A queue is a `deque`

```python
from collections import deque

queue: deque[str] = deque()
queue.append("a")
queue.append("b")
queue.popleft()          # 'a': the oldest
```

Don't use `list.pop(0)`: it shifts every remaining item, so it's O(n). `deque` is O(1) at both ends.

## Step 3 — Wrap them with the right name

```python
class UndoStack:
    def __init__(self, limit: int):
        self._items = deque(maxlen=limit)     # drops the oldest automatically

    def push(self, action) -> None:
        self._items.append(action)

    def pop(self):
        if not self._items:
            raise IndexError("nothing to undo")
        return self._items.pop()
```

A bare list lets anyone call `insert(0, x)`. A small class allows only what makes sense.

## Which tool when

| You need… | Use |
|---|---|
| Undo, matching brackets, depth-first search | Stack: `list` |
| Fair ordering, breadth-first search | Queue: `deque` |
| Only the last N items | `deque(maxlen=N)` |
| Passing work between threads | `queue.Queue` |
| Passing work between `async` tasks | `asyncio.Queue` |
| Most important first | Heap: see the previous topic |

**Check the core:** close this file and write a queue with a maximum size that refuses new items when it's full.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### `queue.Queue`: producers and consumers

```python
import queue

jobs = queue.Queue(maxsize=100)
jobs.put(job)            # waits if the queue is full
job = jobs.get()         # waits if the queue is empty
jobs.task_done()         # lets jobs.join() know this one is finished
```

It has a lock inside, so threads can share it safely. A `maxsize` gives you **back-pressure**: fast producers must wait for slow consumers instead of filling the memory.

### Stopping workers

Put a special value in the queue, such as `None`, once per worker. Each worker stops when it sees one.

### Ring buffer

A fixed array with a moving start position, where indexes wrap around with `% capacity`. It's how bounded queues are often built, and a common interview question.

### Common mistakes

- `list.pop(0)` in a loop: O(n²) overall.
- Checking `if not q.empty(): q.get()` with threads. Another thread may take the item in between. Use `get_nowait()` and handle `queue.Empty`.
- Popping from an empty structure without a clear error.

### In interviews

- Stack: undo/redo, expression evaluation, browser back. Queue: ticket counters, message brokers, elevator requests, rate limiters.
- Expect "what if it's full?": block, refuse, or drop the oldest.

### FastAPI connection

An `asyncio.Queue` with a worker started in `lifespan` gives you simple background processing. Jobs in it are lost on restart, so use a real broker for work that matters.

## Self-check

- [ ] Can I choose between a stack and a queue for a given problem?
- [ ] Can I explain why `list.pop(0)` is slow?
- [ ] Can I name three things to do when a queue is full?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a call centre
2. Refactor recursion and slow queues
3. Build a ring buffer
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
