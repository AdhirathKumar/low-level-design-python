"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from collections import Counter, defaultdict
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. Device defines __eq__ without __hash__, so it can't go in a set.
#   2. add() replaces the user's token list, losing earlier sessions.
#   3. logout() doesn't update by_user, so the two indexes disagree.
#   4. remove_expired() deletes from the dict while looping over it, which
#      raises RuntimeError, and it ignores by_user as well.
#   5. is_valid() builds a list and searches it: O(n) instead of O(1).
#   Also: a session that has expired but isn't cleaned up counts as valid.
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Device:
    user: str
    name: str


class SessionStore:
    def __init__(self) -> None:
        self._by_token: dict[str, tuple[str, int]] = {}
        self._by_user: defaultdict[str, set[str]] = defaultdict(set)

    def add(self, token: str, user: str, expires: int) -> None:
        self._by_token[token] = (user, expires)
        self._by_user[user].add(token)

    def logout(self, token: str) -> None:
        session = self._by_token.pop(token, None)
        if session is None:
            return
        user, _ = session
        self._by_user[user].discard(token)
        if not self._by_user[user]:
            del self._by_user[user]

    def remove_expired(self, now: int) -> None:
        expired = [token for token, (_, expires) in self._by_token.items() if expires < now]
        for token in expired:
            self.logout(token)

    def is_valid(self, token: str, now: int) -> bool:
        return token in self._by_token and self._by_token[token][1] >= now

    def tokens(self, user: str) -> frozenset[str]:
        return frozenset(self._by_user.get(user, ()))


# ---------------------------------------------------------------------------
# Exercise 2: one pass to build an index, one pass to use it
# ---------------------------------------------------------------------------
def order_report(orders: list[dict], customers: list[dict]) -> list[tuple[str, int]]:
    totals: defaultdict[int, int] = defaultdict(int)
    for order in orders:
        totals[order["customer_id"]] += order["amount"]
    return [(customer["name"], totals.get(customer["id"], 0)) for customer in customers]


def duplicate_emails(customers: list[dict]) -> list[str]:
    # Counter remembers the order in which emails were first seen.
    counts = Counter(customer["email"] for customer in customers)
    return [email for email, count in counts.items() if count > 1]


# ---------------------------------------------------------------------------
# Exercise 3: a hash map with chaining
# ---------------------------------------------------------------------------
class HashMap:
    MAX_LOAD = 0.75

    def __init__(self, capacity: int = 8) -> None:
        if capacity < 1:
            raise ValueError("capacity must be positive")
        self._buckets: list[list[tuple[object, object]]] = [[] for _ in range(capacity)]
        self._size = 0

    @property
    def capacity(self) -> int:
        return len(self._buckets)

    def _find(self, key: object) -> tuple[list[tuple[object, object]], int]:
        """Return the key's bucket and its index there, or -1."""
        bucket = self._buckets[hash(key) % len(self._buckets)]
        for index, (existing, _) in enumerate(bucket):
            if existing == key:
                return bucket, index
        return bucket, -1

    def put(self, key: object, value: object) -> None:
        bucket, index = self._find(key)
        if index >= 0:
            bucket[index] = (key, value)
            return
        bucket.append((key, value))
        self._size += 1
        if self._size / len(self._buckets) > self.MAX_LOAD:
            self._grow()

    def _grow(self) -> None:
        entries = [entry for bucket in self._buckets for entry in bucket]
        self._buckets = [[] for _ in range(len(self._buckets) * 2)]
        for key, value in entries:  # the slot depends on the capacity
            self._buckets[hash(key) % len(self._buckets)].append((key, value))

    def get(self, key: object, default: object = None) -> object:
        bucket, index = self._find(key)
        return bucket[index][1] if index >= 0 else default

    def remove(self, key: object) -> None:
        bucket, index = self._find(key)
        if index < 0:
            raise KeyError(key)
        bucket.pop(index)
        self._size -= 1

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: object) -> bool:
        return self._find(key)[1] >= 0


class Colliding:
    """Every instance has the same hash, so they all share one bucket."""

    def __init__(self, name: str) -> None:
        self.name = name

    def __hash__(self) -> int:
        return 1

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Colliding) and self.name == other.name


def main() -> None:
    print("Exercise 1: indexes that agree")
    store = SessionStore()
    store.add("t1", "asha", expires=10)
    store.add("t2", "asha", expires=50)
    store.remove_expired(now=20)
    assert store.tokens("asha") == {"t2"} and not store.is_valid("t1", now=20)
    assert not store.is_valid("t2", now=60) and len({Device("a", "x"), Device("a", "x")}) == 1
    print(f"  asha's sessions: {set(store.tokens('asha'))}")

    print("\nExercise 2: no nested loops")
    customers = [
        {"id": 1, "name": "Asha", "email": "a@x"},
        {"id": 2, "name": "Ravi", "email": "r@x"},
        {"id": 3, "name": "Asha 2", "email": "a@x"},
    ]
    orders = [{"customer_id": 1, "amount": 5}, {"customer_id": 1, "amount": 7}]
    assert order_report(orders, customers) == [("Asha", 12), ("Ravi", 0), ("Asha 2", 0)]
    assert duplicate_emails(customers) == ["a@x"]
    print(f"  {order_report(orders, customers)}")

    print("\nExercise 3: hash map")
    table = HashMap()
    for i in range(100):
        table.put(f"k{i}", i)
    table.put("k5", None)
    table.remove("k6")
    assert len(table) == 99 and "k5" in table and "k6" not in table and table.get("k99") == 99
    print(f"  99 entries in {table.capacity} buckets")
    clash = HashMap()
    clash.put(Colliding("a"), 1)
    clash.put(Colliding("b"), 2)
    assert clash.get(Colliding("a")) == 1 and clash.get(Colliding("b")) == 2
    try:
        table.remove("k6")
    except KeyError as error:
        print(f"  removing a missing key: KeyError {error}")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How does a hash map find a value?
   It hashes the key to a number, and the number picks a slot. It compares
   the key stored there with the one I asked for, and moves on if it's a
   different key. No scan of all entries is needed.

2. What is a collision?
   Two different keys that land in the same slot. Chaining keeps a small list
   in each slot. Open addressing, which Python uses, tries other slots.

3. When is a lookup not O(1)?
   When many keys collide, because of a bad hash function, lookups drift
   towards O(n). An insert that triggers a resize is O(n) too, but it's rare
   enough that the average stays constant.

4. Why can't a list be a key?
   It can change. If its content changed, its hash would too, and the map
   would look in the wrong slot. Python prevents this by making lists
   unhashable. Use a tuple.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
