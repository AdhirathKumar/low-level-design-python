# HashMap / HashSet

**Phase 3 · Week 5 — Data Structures for LLD** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A hash map finds a value by its key in about the same time, however many entries it has.** In Python it's `dict`; a hash set is `set`. In LLD they're your default way to look things up by id.

## Start from what you know: the slow loop

```python
def find_user(users, user_id):
    for user in users:              # 1 million users: up to 1 million checks
        if user.id == user_id:
            return user

users_by_id[user_id]                # about 1 check
```

If you search a list by the same field again and again, build a `dict` keyed by that field. It's the same idea as a database index.

## Step 1 — How it works

1. `hash(key)` turns the key into a number.
2. The number picks a slot in an internal array.
3. If another key is already there (a **collision**), look elsewhere until you find a match or an empty slot.

| Operation | `dict` / `set` | `list` |
|---|---|---|
| Look up, `in` | O(1) on average | O(n) |
| Insert | O(1) on average | O(1) at the end |
| Keep order | Insertion order (`dict` only) | Yes |

## Step 2 — Several indexes over the same objects

```python
class Library:
    def __init__(self):
        self._by_isbn: dict[str, Book] = {}
        self._by_author: defaultdict[str, set[str]] = defaultdict(set)

    def add(self, book: Book) -> None:
        self._by_isbn[book.isbn] = book
        self._by_author[book.author].add(book.isbn)
```

Every way of searching gets its own index. The cost: every change must update all of them, so keep them private and in one class.

## Step 3 — Objects as keys

A key must be **hashable**: its hash may not change while it's in the map. Strings, numbers and tuples are. Lists aren't. For your own keys, use a frozen dataclass:

```python
@dataclass(frozen=True)
class Seat:
    row: str
    number: int

prices = {Seat("A", 1): 500}
prices[Seat("A", 1)]                # 500: equal seats have equal hashes
```

## Which tool when

| You need… | Use |
|---|---|
| Look up by key | `dict` |
| "Have I seen this?", remove duplicates | `set` |
| Group items | `defaultdict(list)` |
| Count items | `Counter` |

**Check the core:** close this file and write a phone directory that can be searched by name and by number.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Collisions and resizing

Two common ways to handle collisions: **chaining** (each slot holds a small list) and **open addressing** (try other slots; CPython does this). When the table gets too full, it grows and every entry is placed again. That one insert is slow, but the average stays O(1). The fill level is the **load factor**.

### `defaultdict` creates on read

`groups["x"]` adds an empty entry even if you only meant to look. Use `groups.get("x")` when reading.

### Changing a dict while looping

Adding or removing keys during a loop raises `RuntimeError`. Loop over `list(d)`.

### Common mistakes

- Using a mutable object as a key, or a hash that includes a field that changes.
- Updating one index and forgetting the other.
- `if key in d.keys()` and `if key in list(d)`: the second is a slow list search. Use `if key in d`.

### In interviews

- "Implement a HashMap" is a real LLD question. Use chaining: it's the easiest to write.
- When you choose a `dict`, say what it's keyed by and why.

### FastAPI connection

In-memory dicts are fine for prototypes, but each worker process has its own copy. Shared state belongs in Redis or a database.

## Self-check

- [ ] Can I explain how a lookup works, including collisions?
- [ ] Can I say what makes an object usable as a key?
- [ ] Can I keep two indexes in step?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a session store
2. Refactor nested loops
3. Build a hash map
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
