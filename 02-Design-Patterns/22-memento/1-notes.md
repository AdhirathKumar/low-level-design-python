# Memento

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Memento saves a snapshot of an object's state so you can restore it later,** without exposing that state to everyone else.

## Start from what you know: database savepoints

```python
with session.begin_nested():     # SAVEPOINT
    risky_update()               # on error, back to the savepoint
```

You mark a point, try something, and return to it if needed. You don't list which columns changed.

## Step 1 — Three roles

| Role | Job | Example |
|---|---|---|
| Originator | Has the state; creates and restores snapshots | `Game` |
| Memento | The snapshot: immutable | `GameSnapshot` |
| Caretaker | Stores snapshots, never looks inside | `SaveSlots` |

## Step 2 — An immutable snapshot

```python
@dataclass(frozen=True)
class GameSnapshot:
    level: int
    health: int
    items: tuple[str, ...]           # a tuple, not the live list
```

## Step 3 — The object saves and restores itself

```python
class Game:
    def __init__(self):
        self.level = 1
        self.health = 100
        self._items: list[str] = []

    def save(self) -> GameSnapshot:
        return GameSnapshot(self.level, self.health, tuple(self._items))

    def restore(self, snapshot: GameSnapshot) -> None:
        self.level = snapshot.level
        self.health = snapshot.health
        self._items = list(snapshot.items)       # copy back into a new list
```

Copy on the way out **and** on the way in. Otherwise the game and the snapshot share a list, and the "saved" state changes as you play.

## Step 4 — The caretaker only stores

```python
class SaveSlots:
    def __init__(self):
        self._slots: dict[str, GameSnapshot] = {}

    def put(self, name: str, snapshot: GameSnapshot) -> None:
        self._slots[name] = snapshot

    def get(self, name: str) -> GameSnapshot:
        return self._slots[name]
```

**Check the core:** close this file and add save and restore to a text editor with text and a cursor position.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Memento vs Command for undo

| | Memento | Command |
|---|---|---|
| Stores | The whole state | The action and how to reverse it |
| Memory | More | Less |
| Good when | State is small, or reversing is hard | State is large, and actions reverse easily |

They combine well: a snapshot every 50 commands, then replay from there.

### Limit the history

Unlimited snapshots use unlimited memory. `collections.deque(maxlen=50)` drops the oldest one.

### Saving to disk

If snapshots outlive the program, add a version number and store them as JSON. Avoid `pickle` for data you don't control: loading it can run code.

### Common mistakes

- **A shallow snapshot** that shares mutable parts.
- **The caretaker editing snapshots.** Make them frozen.
- **Forgetting a field** when the class grows. A test that saves, changes everything and restores will catch it.

### In interviews

- Uses: undo in editors, game saves, form drafts, configuration rollback.
- Mention the memory cost before you're asked.

### FastAPI connection

"Save as draft" and version history endpoints store mementos. Keep old versions immutable: a restore creates a *new* version with the old content.

## Self-check

- [ ] Can I name the three roles?
- [ ] Can I explain why both copies are needed?
- [ ] Can I choose between Memento and Command?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a game save
2. Refactor undo that knows too much
3. Build configuration with rollback
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
