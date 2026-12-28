# Doubly LinkedList

**Phase 3 · Week 5 — Data Structures for LLD** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A doubly linked list is a chain of nodes where each one knows its previous and next neighbour.** Its strength: if you're already holding a node, you can remove or move it in O(1).

In LLD it matters mostly for one famous problem, the **LRU cache**.

## Start from what you know: browser history

Each page links to the one before and the one after. Going back or forward is one step. Removing a page joins its two neighbours; nothing else moves.

In a Python `list`, removing from the middle shifts everything after it, which is O(n).

## Step 1 — The node

```python
class Node:
    __slots__ = ("value", "prev", "next")

    def __init__(self, value=None):
        self.value = value
        self.prev: "Node | None" = None
        self.next: "Node | None" = None
```

## Step 2 — Sentinels remove the special cases

Without care, every operation needs checks: is the list empty? Is this the first node? The last? Put a dummy node at each end, and every real node always has two neighbours:

```python
class DoublyLinkedList:
    def __init__(self):
        self._head = Node()               # dummy
        self._tail = Node()               # dummy
        self._head.next = self._tail
        self._tail.prev = self._head
```

```text
head <-> A <-> B <-> tail
```

## Step 3 — Two small operations do everything

```python
def _insert_after(self, node: Node, new: Node) -> None:
    new.prev, new.next = node, node.next
    node.next.prev = new                  # the old neighbour first
    node.next = new

def _unlink(self, node: Node) -> None:
    node.prev.next = node.next            # neighbours skip over it
    node.next.prev = node.prev
```

"Add to front", "add to back", "move to front" and "remove last" are all one or two calls to these.

## Compared with a list

| Operation | `list` | Linked list |
|---|---|---|
| Get item by position | O(1) | O(n) |
| Add or remove at the end | O(1) | O(1) |
| Add or remove at the front | O(n) | O(1) |
| Remove a node you already hold | O(n) | **O(1)** |
| Find a value | O(n) | O(n) |

**Check the core:** close this file and draw, then write, `_unlink` and `_insert_after`.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Pair it with a dict

A linked list can't *find* anything quickly; a dict can't keep things in *order of use*. Together they do both: `dict[key] -> node`. That's an LRU cache, covered in Phase 4.

### Python already has these

- `collections.deque`: fast at both ends. Use it for queues.
- `collections.OrderedDict`: a dict plus a linked list, with `move_to_end()` in O(1).

In real code, use them. Interviewers ask for the hand-written version to see the pointers.

### Common mistakes

- **Wrong order of assignments,** so that you lose the rest of the chain. Set the new node's links first.
- **Forgetting one direction.** Walking forwards works, walking backwards doesn't. Test both.
- **Removing a node twice.** Clear its links when you unlink it, so the mistake shows.
- **Dropping the size counter** out of step with the nodes.

### In interviews

- Uses: LRU cache, playlists, undo history, text editor lines, browser tabs.
- Say "I'll use sentinel nodes to avoid edge cases". It saves time and bugs.

### FastAPI connection

None directly. It's the structure inside caches you use, such as `functools.lru_cache`.

## Self-check

- [ ] Can I explain what's O(1) here that isn't in a list?
- [ ] Can I explain what sentinels are for?
- [ ] Can I write insert and unlink without notes?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in the pointers
2. Refactor a playlist built on a list
3. Build a browser history
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
