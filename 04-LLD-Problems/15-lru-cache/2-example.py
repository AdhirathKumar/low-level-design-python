"""Cache System (LRU) in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import threading
import time
from abc import ABC, abstractmethod
from collections import OrderedDict, defaultdict
from collections.abc import Callable, Hashable


# Demo 1: the version interviewers ask for.
class Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: Hashable = None, value: object = None) -> None:
        self.key = key
        self.value = value
        self.prev: Node | None = None
        self.next: Node | None = None


class LRUCache:
    def __init__(self, capacity: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._capacity = capacity
        self._nodes: dict[Hashable, Node] = {}
        self._head, self._tail = Node(), Node()  # newest next to head
        self._head.next, self._tail.prev = self._tail, self._head
        self._lock = threading.Lock()

    def _unlink(self, node: Node) -> None:
        node.prev.next, node.next.prev = node.next, node.prev

    def _to_front(self, node: Node) -> None:
        node.prev, node.next = self._head, self._head.next
        self._head.next.prev = node
        self._head.next = node

    def get(self, key: Hashable, default: object = None) -> object:
        with self._lock:  # reading changes the order, so it needs the lock too
            node = self._nodes.get(key)
            if node is None:
                return default
            self._unlink(node)
            self._to_front(node)
            return node.value

    def put(self, key: Hashable, value: object) -> None:
        with self._lock:
            node = self._nodes.get(key)
            if node is not None:
                node.value = value
                self._unlink(node)
            else:
                if len(self._nodes) == self._capacity:
                    oldest = self._tail.prev
                    self._unlink(oldest)
                    del self._nodes[oldest.key]  # this is why nodes store the key
                node = self._nodes[key] = Node(key, value)
            self._to_front(node)

    def keys(self) -> list[Hashable]:
        """Newest first."""
        with self._lock:
            result, node = [], self._head.next
            while node is not self._tail:
                result.append(node.key)
                node = node.next
            return result


# Demo 2: a cache with exchangeable removal rules and time limits.
class EvictionPolicy(ABC):
    @abstractmethod
    def touched(self, key: Hashable) -> None: ...

    @abstractmethod
    def removed(self, key: Hashable) -> None: ...

    @abstractmethod
    def victim(self) -> Hashable: ...


class LRU(EvictionPolicy):
    def __init__(self) -> None:
        self._order: OrderedDict[Hashable, None] = OrderedDict()

    def touched(self, key: Hashable) -> None:
        self._order[key] = None
        self._order.move_to_end(key)

    def removed(self, key: Hashable) -> None:
        del self._order[key]

    def victim(self) -> Hashable:
        return next(iter(self._order))


class LFU(EvictionPolicy):
    """Fewest uses first; among equals, the least recently used."""

    def __init__(self) -> None:
        self._counts: dict[Hashable, int] = {}
        self._groups: defaultdict[int, OrderedDict[Hashable, None]] = defaultdict(OrderedDict)

    def touched(self, key: Hashable) -> None:
        count = self._counts.get(key, 0)
        if count:
            self._leave_group(key, count)
        self._counts[key] = count + 1
        self._groups[count + 1][key] = None

    def _leave_group(self, key: Hashable, count: int) -> None:
        del self._groups[count][key]
        if not self._groups[count]:
            del self._groups[count]

    def removed(self, key: Hashable) -> None:
        self._leave_group(key, self._counts.pop(key))

    def victim(self) -> Hashable:
        # O(number of different counts). Tracking the lowest makes it O(1).
        return next(iter(self._groups[min(self._groups)]))


class Cache:
    def __init__(self, capacity: int, policy: EvictionPolicy, clock: Callable[[], float] = time.monotonic) -> None:
        self._capacity = capacity
        self._policy = policy
        self._clock = clock
        self._data: dict[Hashable, tuple[object, float]] = {}
        self._lock = threading.Lock()

    def get(self, key: Hashable, default: object = None) -> object:
        with self._lock:
            if key not in self._data:
                return default
            value, expires_at = self._data[key]
            if expires_at <= self._clock():
                self._remove(key)
                return default
            self._policy.touched(key)
            return value

    def put(self, key: Hashable, value: object, ttl: float = float("inf")) -> None:
        with self._lock:
            if key not in self._data and len(self._data) == self._capacity:
                self._remove(self._policy.victim())
            self._data[key] = (value, self._clock() + ttl)
            self._policy.touched(key)

    def _remove(self, key: Hashable) -> None:
        del self._data[key]
        self._policy.removed(key)

    def __contains__(self, key: Hashable) -> bool:
        with self._lock:
            return key in self._data


def main() -> None:
    print("Demo 1: dict + linked list, capacity 3")
    cache = LRUCache(3)
    for key in "abc":
        cache.put(key, key.upper())
    cache.get("a")
    cache.put("d", "D")
    print(f"  'a' was used, so 'b' had to go: {cache.keys()}")

    print("\nDemo 2: same accesses, different rules")
    for policy in (LRU(), LFU()):
        cache = Cache(2, policy)
        cache.put("popular", 1)
        for _ in range(5):
            cache.get("popular")
        cache.put("recent", 2)
        cache.put("new", 3)
        kept = [key for key in ("popular", "recent", "new") if key in cache]
        print(f"  {type(policy).__name__} keeps {kept}")

    print("\nDemo 3: time limits, without waiting")
    now = [0.0]
    cache = Cache(2, LRU(), clock=lambda: now[0])
    cache.put("session", "asha", ttl=60)
    now[0] = 59
    print(f"  after 59 s: {cache.get('session')}")
    now[0] = 60
    print(f"  after 60 s: {cache.get('session')}")


if __name__ == "__main__":
    main()
