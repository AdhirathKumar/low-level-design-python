# Cache System (LRU)

**Phase 4 · Weeks 7–8 — Intermediate Problems** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The problem

Design an in-memory cache.

1. `get(key)` and `put(key, value)`, both in **O(1)**.
2. The cache has a fixed capacity. When it's full, the **least recently used** entry is removed.
3. Entries can have a time limit (TTL).
4. It's safe to use from many threads.
5. The removal rule can be exchanged: LRU, LFU, FIFO.

**Out of scope:** a cache spread over several servers, saving to disk.

> **Stop here and try it first.** Design and code it yourself in `practice/`, for 60 to 90 minutes. Then read on and compare. You'll learn far more from the differences than from reading the answer.

## Questions to ask first

- Does `get` count as "use"? *(Yes. That's what makes it LRU and not FIFO.)*
- Is the limit a number of entries, or memory? *(Entries.)*
- What does `get` return for a missing key? *(`None`, or a default. A stored `None` should still be distinguishable.)*

## Why it needs two structures

| Need | Dict | Linked list |
|---|---|---|
| Find by key | O(1) ✅ | O(n) |
| Know which is oldest | ❌ | O(1): the end of the list ✅ |
| Move an entry to the front | ❌ | O(1), if you hold the node ✅ |

Together: the dict maps `key -> node`, and the nodes form a doubly linked list ordered by use.

```text
dict:  A ──┐   B ──┐   C ──┐
           v       v       v
head <->  [A] <-> [B] <-> [C]  <-> tail
          newest           oldest: removed first
```

- **get:** find the node, move it to the front.
- **put, new:** add to the front. If there are too many, remove the one at the end **and its dict entry**.
- **put, existing:** change the value, move to the front.

## The short Python version

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity: int):
        self._capacity = capacity
        self._data: OrderedDict = OrderedDict()

    def get(self, key, default=None):
        if key not in self._data:
            return default
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key, value) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)       # the oldest
```

`OrderedDict` has the linked list built in. In an interview, offer this version, and then ask: "Shall I write the linked list myself?" The answer is usually yes.

**Check the core:** close this file and explain why the node must store its key.

---

## Going deeper

### Why the node stores the key

When you remove the last node from the list, you must also delete it from the dict. For that you need its key.

### Exchangeable rules

Separate *storing* from *choosing whom to remove*:

```python
class EvictionPolicy(ABC):
    @abstractmethod
    def touched(self, key) -> None: ...
    @abstractmethod
    def removed(self, key) -> None: ...
    @abstractmethod
    def victim(self): ...
```

The example implements LRU and LFU this way.

### LFU in O(1)

**Least frequently used** needs a count per key. Keep the keys grouped by count, in order of use, and remember the lowest count. The example shows it.

### Time limits

Store `expires_at` with the value and check it in `get`: *lazy* expiry. Entries nobody asks for stay until they're pushed out, which is fine because the capacity is limited.

### Cache stampede

A popular entry expires, and 100 requests all calculate it again at once. Let the first one calculate while the others wait: one lock per key. Exercise 3.

### Common mistakes

- Forgetting to move an entry to the front on `get` or on updating it.
- Removing from the list but not from the dict.
- `if value:` to test for a hit: 0, `""` and `None` are valid values.
- Reads without a lock. In LRU, `get` changes the list.

### In real code

Use `functools.lru_cache` for functions, `cachetools` for more options, and Redis when several processes share the cache.

### As a FastAPI service

Cache results of slow calls in a dependency, with a short time limit. Remember that each worker process has its own cache.

## Self-check

- [ ] Can I write the linked-list version in 20 minutes?
- [ ] Can I explain why both structures are needed?
- [ ] Can I explain LRU vs LFU, and when each is better?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an LRU cache
2. Refactor caching out of the business code
3. Build a cache that loads once
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
