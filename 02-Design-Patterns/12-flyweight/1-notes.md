# Flyweight

**Phase 2 · Week 3 — Structural Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Flyweight saves memory by sharing the parts that are identical across many objects.** Instead of a million objects each holding the same data, they point to a few shared ones.

It's an optimization. Use it when you've measured a memory problem, or when an interviewer says "millions of…".

## Start from what you know: database normalisation

```text
orders: id, product_id, quantity          -- a million rows
products: id, name, description, image    -- a hundred rows
```

You don't store the product description in every order. You store an id that points to one shared row. Flyweight does the same for objects in memory.

## Step 1 — The wasteful version

```python
class Tree:
    def __init__(self, x, y, species, colour, texture):
        self.x, self.y = x, y
        self.species = species
        self.colour = colour
        self.texture = texture          # a large image: one copy per tree?
```

## Step 2 — Split the state in two

| | Meaning | Tree example |
|---|---|---|
| **Intrinsic** | The same for many objects, never changes | Species, colour, texture |
| **Extrinsic** | Different for each object | Position |

```python
@dataclass(frozen=True)
class TreeType:                         # the flyweight: shared, so immutable
    species: str
    colour: str
    texture: bytes

class Tree:
    def __init__(self, x: int, y: int, kind: TreeType):
        self.x, self.y = x, y
        self.kind = kind                # a reference, not a copy
```

## Step 3 — A factory that reuses

```python
class TreeTypes:
    def __init__(self):
        self._types: dict[tuple[str, str], TreeType] = {}

    def get(self, species: str, colour: str) -> TreeType:
        key = (species, colour)
        if key not in self._types:
            self._types[key] = TreeType(species, colour, load_texture(species))
        return self._types[key]
```

A million trees, and perhaps five `TreeType` objects.

**Check the core:** close this file and name the intrinsic and extrinsic state of a chess piece, then of a character in a text editor.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Why it must be immutable

If one tree could change `kind.colour`, every tree of that kind would change. Freeze it.

### `__slots__`: smaller objects

A normal object keeps its attributes in a `dict`. `__slots__` removes that:

```python
class Tree:
    __slots__ = ("x", "y", "kind")      # no __dict__, fixed attributes
```

It typically saves a large share of each small object's memory. `@dataclass(slots=True)` does it for you from Python 3.10.

### Python already does this

- Small integers are cached: in CPython, `a = 7; b = 7` give the same object.
- `sys.intern(text)` keeps one copy of equal strings. That's useful when you parse millions of rows with repeated values.

Never rely on `is` for comparing numbers or text, though.

### Flyweight vs Singleton vs cache

- **Singleton:** one instance of a class. **Flyweight:** one instance *per distinct value*.
- A cache may drop entries. A flyweight pool usually keeps them. Use `weakref.WeakValueDictionary` if unused ones should disappear.

### In interviews

- Uses: text editor characters, map markers, game particles, chess pieces.
- Do the maths aloud: "1 million trees × 1 MB texture is 1 TB; five shared textures are 5 MB."

### FastAPI connection

You'll rarely need it in an API. The nearest case is loading large reference data once and having every request share it, read-only.

## Self-check

- [ ] Can I split an object's state into intrinsic and extrinsic?
- [ ] Can I explain why a flyweight must be immutable?
- [ ] Can I say what `__slots__` does?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a text editor
2. Refactor a memory-hungry marker list
3. Build a chess piece pool
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
