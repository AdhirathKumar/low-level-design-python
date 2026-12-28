# Iterator

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Iterator lets callers go through a collection one item at a time without knowing how it's stored.** Python has this built in: it's what makes `for` work.

## Start from what you know: `for`

```python
for user in users: ...          # a list
for line in file: ...           # a file
for row in session.scalars(q): ...   # a database cursor
```

Three very different sources, one loop. Each one provides an iterator.

## Step 1 — What `for` really does

```python
iterator = iter([10, 20])       # calls __iter__
next(iterator)                  # 10, calls __next__
next(iterator)                  # 20
next(iterator)                  # raises StopIteration, and `for` stops
```

## Step 2 — Make your class work with `for`

The easy way is a **generator**: a method that uses `yield`.

```python
class Playlist:
    def __init__(self, songs: list[str]):
        self._songs = list(songs)

    def __iter__(self):
        for song in self._songs:
            yield song          # pauses here until the next item is wanted

list(Playlist(["a", "b"]))      # ['a', 'b']
```

`yield` hands out one value and pauses the function. Python builds the iterator for you.

## Step 3 — The textbook version

```python
class PlaylistIterator:
    def __init__(self, songs: list[str]):
        self._songs = songs
        self._index = 0         # where we are

    def __iter__(self):
        return self

    def __next__(self) -> str:
        if self._index == len(self._songs):
            raise StopIteration
        song = self._songs[self._index]
        self._index += 1
        return song
```

Interviewers may ask for this one, because it shows where the position is kept.

## Step 4 — More than one way to walk

```python
def shuffled(self, rng):
    yield from rng.sample(self._songs, len(self._songs))

def by_length(self):
    yield from sorted(self._songs, key=len)
```

Each walk is its own method; the storage stays private.

## Iterable vs iterator

| | Iterable | Iterator |
|---|---|---|
| Has | `__iter__` | `__iter__` and `__next__` |
| Example | A list, your `Playlist` | What `iter()` returns, a generator |
| Loop twice? | Yes, each loop gets a new iterator | No, it's used up |

**Check the core:** close this file and write a `Countdown(n)` class that you can loop over twice.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Lazy means cheap

A generator produces items on demand, so it can handle endless or huge sequences:

```python
from itertools import islice

def ids():
    n = 1
    while True:
        yield n
        n += 1

list(islice(ids(), 3))          # [1, 2, 3]
```

### Iterating over trees

`yield from` hands over to another iterator, so walking a tree is short. See `walk()` in the Composite topic.

### Common mistakes

- **Returning `self` from the collection's `__iter__`** and keeping the position on the collection. Two loops then interfere with each other.
- **Changing a collection while looping over it.** Items get skipped, or a `dict` raises `RuntimeError`.
- **Using a generator twice.** The second loop is silently empty.

### In interviews

- Uses: walking a file system, paging through results, a custom collection.
- Add `__len__` and `__contains__` too, so that `len(x)` and `in` work.

### FastAPI connection

`StreamingResponse` takes a generator, so you can send a large export without loading it all. `yield` dependencies use the same mechanism: run setup, pause while the request is handled, then clean up.

## Self-check

- [ ] Can I explain iterable vs iterator?
- [ ] Can I write both the generator and the class version?
- [ ] Can I explain why a generator can be used only once?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a number range
2. Refactor paging code out of the callers
3. Build a binary tree with three walks
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
