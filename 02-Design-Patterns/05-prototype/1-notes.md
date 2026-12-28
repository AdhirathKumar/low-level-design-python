# Prototype

**Phase 2 · Week 2 — Creational Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Prototype creates new objects by copying an existing one,** instead of building each from scratch. You copy a ready-made example, then change what's different.

## Start from what you know: `model_copy`

```python
base = Settings(region="ap-south-1", timeout=30, retries=3)
slow = base.model_copy(update={"timeout": 120})
```

That's Prototype: start from an example, and change one thing.

## Step 1 — Assignment is not copying

```python
template = {"title": "Report", "tags": ["draft"]}
report = template                 # same dict, second name
report["title"] = "Q1"
template["title"]                 # 'Q1' ❌
```

## Step 2 — Shallow vs deep copy

```python
import copy

report = copy.copy(template)      # new outer dict, SAME inner list
report["tags"].append("urgent")
template["tags"]                  # ['draft', 'urgent'] ❌

report = copy.deepcopy(template)  # copies everything inside too
```

| | Outer object | Nested objects | Use when |
|---|---|---|---|
| `b = a` | Shared | Shared | You want a second name |
| `copy.copy(a)` | New | Shared | Nested parts never change |
| `copy.deepcopy(a)` | New | New | Nested parts can change |

## Step 3 — A `clone()` method

```python
class Enemy:
    def __init__(self, name: str, hp: int, items: list[str]):
        self.name, self.hp, self.items = name, hp, items

    def clone(self) -> "Enemy":
        return copy.deepcopy(self)
```

Callers don't need to know which kind of copy is right. The class decides.

## Step 4 — A registry of prototypes

```python
class EnemyRegistry:
    def __init__(self):
        self._prototypes: dict[str, Enemy] = {}

    def register(self, key: str, prototype: Enemy) -> None:
        self._prototypes[key] = prototype

    def spawn(self, key: str) -> Enemy:
        return self._prototypes[key].clone()      # never hand out the original
```

New enemy types are now *data*: register another example, with no new class.

## When to use it

| Situation | Use |
|---|---|
| Creating is slow (loading, computing) and copies are cheap | Prototype |
| Many preset configurations of one class | Prototype registry |
| A small change to a frozen object | `dataclasses.replace()` |
| Objects are simple to create | Just call the class |

**Check the core:** close this file and show, with a nested list, how shallow and deep copies differ.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Controlling the copy

`deepcopy` copies *everything* reachable, including things you'd rather share, and it fails on locks and open connections. Define `__deepcopy__` to choose:

```python
def __deepcopy__(self, memo):
    return Enemy(self.name, self.hp, copy.deepcopy(self.items, memo))
```

`memo` tracks what's been copied already, so objects that refer to each other don't loop forever. Pass it on.

### Identity should not be copied

If an object has an id or a created time, a clone usually needs new ones. Otherwise you have two orders with the same id.

### `dataclasses.replace()` is shallow

`replace(config, name="x")` shares any nested list with the original. That's safe if the nested parts are immutable, such as tuples.

### Common mistakes

- Handing out the registered prototype itself.
- Using a shallow copy with mutable parts inside.
- Deep-copying huge object graphs in a hot path. It's slow.

### In interviews

- Typical uses: spawning game characters, document templates, copying a board to try a move in chess.
- Expect "shallow or deep?". Answer by asking which nested parts can change.

### FastAPI connection

`model_copy(update=...)` skips validation, and it's shallow unless you pass `deep=True`. Never modify a cached object from `@lru_cache`; copy it first.

## Self-check

- [ ] Can I predict what a shallow copy shares?
- [ ] Can I write a prototype registry that protects its originals?
- [ ] Can I say when `deepcopy` is the wrong tool?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a document template
2. Refactor slow, repeated setup
3. Build a server preset library
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
