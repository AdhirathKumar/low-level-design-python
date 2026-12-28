# Cache System (LRU) — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Cache System (LRU) in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an LRU cache

*Tests: the details everyone gets wrong once.*

Find **at least 4** problems.

```python
class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.data = {}
        self.order = []                     # oldest first

    def get(self, key):
        if self.data.get(key):
            return self.data[key]
        return None

    def put(self, key, value):
        if len(self.data) >= self.capacity:
            oldest = self.order.pop(0)
            del self.data[oldest]
        self.data[key] = value
        self.order.append(key)
```

> Hint: with a capacity of 2, put a and b, get a, then put c. Store the value 0. Update an existing key when the cache is full, and then add more keys.

---

## Exercise 2 — Refactor caching out of the business code

*Tests: separating concerns.*

```python
import time

class ProductService:
    def __init__(self, load):
        self.load = load
        self.cache = {}
        self.times = {}
        self.hits = 0
        self.misses = 0

    def product(self, product_id):
        if product_id in self.cache and time.time() - self.times[product_id] < 60:
            self.hits += 1
            return self.cache[product_id]
        self.misses += 1
        value = self.load(product_id)
        self.cache[product_id] = value
        self.times[product_id] = time.time()
        return value

    def price(self, product_id):
        return self.product(product_id)["price"]
```

Refactor so that:
1. `ProductService` knows nothing about caching.
2. A decorator `@cached(ttl=60, clock=...)` works for any function, and handles keyword arguments.
3. The wrapped function has `stats()` and `forget(*args)`.
4. If `load` raises an error, nothing is cached.
5. Time can be controlled in tests, and doesn't jump when the system clock changes.

---

## Exercise 3 — Build a cache that loads once

*Tests: stopping a stampede.*

1. `LoadingCache(capacity, load)` has `get(key)`, which loads missing values itself.
2. When 50 threads ask for the same missing key at once, `load` runs **once**. The others wait for the result.
3. Loading one key doesn't block other keys.
4. If `load` fails, everyone waiting gets the error, and the next `get` tries again.
5. The oldest entries are removed (LRU), and a key that's loading isn't counted.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. Why does an LRU cache need a dict *and* a linked list?
2. LRU or LFU: when is each better?
3. Why does `get` need a lock?
4. What is a cache stampede, and what can you do about it?
