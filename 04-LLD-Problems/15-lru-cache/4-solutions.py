"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import functools
import threading
import time
from collections import OrderedDict
from collections.abc import Callable, Hashable
from concurrent.futures import Future


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. get() doesn't update the order, so this is FIFO, not LRU.
#   2. `if self.data.get(key)` treats stored values like 0 or "" as missing.
#   3. Updating an existing key in a full cache removes another entry although
#      no space is needed.
#   4. Updating adds the key to `order` again. Later the old entry in `order`
#      removes a key that's still in use, or raises a KeyError.
#   5. pop(0) on a list is O(n).
# ---------------------------------------------------------------------------
class LRUCache:
    def __init__(self, capacity: int) -> None:
        self._capacity = capacity
        self._data: OrderedDict[Hashable, object] = OrderedDict()

    def get(self, key: Hashable) -> object:
        if key not in self._data:
            return None
        self._data.move_to_end(key)
        return self._data[key]

    def put(self, key: Hashable, value: object) -> None:
        self._data[key] = value
        self._data.move_to_end(key)
        if len(self._data) > self._capacity:
            self._data.popitem(last=False)


# ---------------------------------------------------------------------------
# Exercise 2: caching as a decorator. time.monotonic never jumps.
# ---------------------------------------------------------------------------
def cached(ttl: float, clock: Callable[[], float] = time.monotonic) -> Callable:
    def decorator(func: Callable) -> Callable:
        store: dict[Hashable, tuple[object, float]] = {}
        counts = {"hits": 0, "misses": 0}

        def make_key(args: tuple, kwargs: dict) -> Hashable:
            return args, tuple(sorted(kwargs.items()))

        @functools.wraps(func)
        def wrapper(*args: object, **kwargs: object) -> object:
            key = make_key(args, kwargs)
            if key in store and clock() < store[key][1]:
                counts["hits"] += 1
                return store[key][0]
            counts["misses"] += 1
            value = func(*args, **kwargs)  # if this raises, nothing is stored
            store[key] = (value, clock() + ttl)
            return value

        wrapper.stats = lambda: dict(counts)
        wrapper.forget = lambda *args, **kwargs: store.pop(make_key(args, kwargs), None)
        return wrapper
    return decorator


class ProductService:
    def __init__(self, load: Callable[[str], dict]) -> None:
        self._load = load  # may or may not be cached: not our business

    def price(self, product_id: str) -> int:
        return self._load(product_id)["price"]


# ---------------------------------------------------------------------------
# Exercise 3: a Future per key that's being loaded. The first thread creates it
# and does the work; the others wait for its result.
# ---------------------------------------------------------------------------
class LoadingCache:
    def __init__(self, capacity: int, load: Callable[[str], object]) -> None:
        self._capacity = capacity
        self._load = load
        self._data: OrderedDict[str, object] = OrderedDict()
        self._loading: dict[str, Future] = {}
        self._lock = threading.Lock()

    def get(self, key: str) -> object:
        with self._lock:
            if key in self._data:
                self._data.move_to_end(key)
                return self._data[key]
            future = self._loading.get(key)
            first = future is None
            if first:
                future = self._loading[key] = Future()
        if first:  # outside the lock, so other keys aren't blocked
            self._run(key, future)
        return future.result()  # waits, and raises if loading failed

    def _run(self, key: str, future: Future) -> None:
        try:
            value = self._load(key)
        except Exception as error:
            with self._lock:
                del self._loading[key]  # so the next get() tries again
            future.set_exception(error)
            return
        with self._lock:
            del self._loading[key]
            self._data[key] = value
            if len(self._data) > self._capacity:
                self._data.popitem(last=False)
        future.set_result(value)


def run_all(count: int, action: Callable[[], None]) -> None:
    threads = [threading.Thread(target=action) for _ in range(count)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


def main() -> None:
    print("Exercise 1: LRU")
    cache = LRUCache(2)
    cache.put("a", 0)
    cache.put("b", 2)
    assert cache.get("a") == 0
    cache.put("a", 1)
    assert cache.get("b") == 2 and cache.get("a") == 1
    cache.put("c", 3)
    assert cache.get("b") is None and cache.get("a") == 1
    print("  reading counts as use, 0 is a value, updates remove nothing")

    print("\nExercise 2: caching as a decorator")
    now, loads = [0.0], []

    @cached(ttl=60, clock=lambda: now[0])
    def load(product_id: str) -> dict:
        loads.append(product_id)
        if product_id == "bad":
            raise LookupError(product_id)
        return {"price": 100 + len(loads)}

    service = ProductService(load)
    assert service.price("p1") == service.price("p1") == 101
    now[0] = 60
    assert service.price("p1") == 102
    load.forget("p1")
    assert service.price("p1") == 103
    for _ in range(2):
        try:
            service.price("bad")
        except LookupError:
            pass
    assert loads.count("bad") == 2
    print(f"  {load.stats()}")

    print("\nExercise 3: 50 threads, one load")
    calls: list[str] = []

    def slow_load(key: str) -> str:
        calls.append(key)
        time.sleep(0.02)
        if key == "broken" and calls.count(key) == 1:
            raise ConnectionError("database down")
        return key.upper()

    loading, results, errors = LoadingCache(2, slow_load), [], []
    run_all(50, lambda: results.append(loading.get("a")))
    assert calls == ["a"] and results == ["A"] * 50

    def get_broken() -> None:
        try:
            loading.get("broken")
        except ConnectionError as error:
            errors.append(error)

    run_all(5, get_broken)
    assert len(errors) == 5 and loading.get("broken") == "BROKEN"
    loading.get("c")
    calls.clear()
    loading.get("a")
    assert calls == ["a"]  # it was the oldest and had been removed
    print(f"  loads: 1 for 50 threads; {len(errors)} threads saw the error, then it worked")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why both structures?
   The dict finds an entry in O(1), but doesn't know the order of use. The
   linked list keeps that order and moves or removes a known node in O(1),
   but can't search. The dict points to the nodes, so both are fast.

2. LRU or LFU?
   LRU fits when recent use predicts the next use, and it adapts quickly. LFU
   fits when some items are popular for a long time, because a burst of new
   items doesn't push them out. LFU can keep items that used to be popular.

3. Why does get need a lock?
   In LRU, reading moves the entry to the front and changes several links.
   Two threads doing that at once can break the list.

4. What is a stampede?
   A popular entry expires and many requests load it at the same moment. Let
   one request load while the others wait, renew entries a little before they
   expire, or vary the time limits so they don't all end together.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
