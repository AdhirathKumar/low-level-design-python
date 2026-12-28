# Classes & Objects

**Phase 1 · Week 1 — Core OOPs Concepts** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A class is a blueprint; an object is one thing built from it.** The class says what data and behaviour each object has. Each object keeps its own values.

You already create objects all day. This topic is about designing the classes well.

## Start from what you know: Pydantic models

```python
class User(BaseModel):
    id: int
    name: str

a = User(id=1, name="Asha")
b = User(id=1, name="Asha")
a == b                # True: Pydantic compares values for you
print(a)              # id=1 name='Asha': readable for free
```

Pydantic wrote `__init__`, `__eq__` and `__repr__` for you. A plain class gives you none of that.

## Step 1 — A plain class

```python
class Book:
    def __init__(self, title: str, copies: int):
        self.title = title            # instance attributes: one per object
        self.copies = copies

    def borrow(self) -> None:
        if self.copies == 0:
            raise ValueError("no copies left")
        self.copies -= 1
```

`self` is the object the method was called on. `book.borrow()` is really `Book.borrow(book)`.

## Step 2 — Class attributes are shared

```python
class Book:
    MAX_LOAN_DAYS = 14                # one value, shared by every Book
    tags = []                         # ❌ one LIST, shared by every Book

a, b = Book(), Book()
a.tags.append("python")
b.tags                                # ['python']
```

Constants belong on the class. Anything that changes per object belongs in `__init__`.

## Step 3 — Dunder methods: fit in with Python

```python
class Book:
    def __init__(self, isbn: str, title: str):
        self.isbn = isbn
        self.title = title

    def __repr__(self):               # what you see in logs and the debugger
        return f"Book({self.isbn!r}, {self.title!r})"

    def __eq__(self, other):          # when are two books the same?
        if not isinstance(other, Book):
            return NotImplemented
        return self.isbn == other.isbn

    def __hash__(self):               # needed for sets and dict keys
        return hash(self.isbn)
```

Without `__eq__`, two books with the same ISBN are different, because Python compares identity. If you define `__eq__` without `__hash__`, the class can't go in a `set` or be a `dict` key.

## Step 4 — Let `@dataclass` write it

```python
from dataclasses import dataclass, field

@dataclass
class Book:
    isbn: str
    title: str
    tags: list[str] = field(default_factory=list)   # a new list per object
```

That gives you `__init__`, `__repr__` and `__eq__`, like Pydantic but without validation.

## Which tool when

| You need… | Use |
|---|---|
| Validated data from outside | Pydantic model |
| Mostly data, inside your domain | `@dataclass` |
| A value that never changes, usable as a key | `@dataclass(frozen=True)` |
| State with rules and behaviour | A plain class |

**Check the core:** close this file and write a class with a constant, a per-object list, `__repr__`, `__eq__` and `__hash__`.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Three kinds of method

```python
class Temperature:
    def __init__(self, celsius: float):
        self.celsius = celsius

    def is_hot(self) -> bool:                 # needs the object
        return self.celsius > 30

    @classmethod
    def from_fahrenheit(cls, f: float):       # needs the class: builds one
        return cls((f - 32) * 5 / 9)

    @staticmethod
    def is_valid(celsius: float) -> bool:     # needs neither
        return celsius >= -273.15
```

If a static method doesn't clearly belong to the class, make it a plain function.

### Entities and value objects

- **Entity:** has an identity. Two members named Asha are different people. Compare by id.
- **Value object:** is its values. Two `Money(100, "INR")` are the same. Use a frozen dataclass.

### How classes relate

| Relationship | Meaning | Example |
|---|---|---|
| Association | Knows about | `Member` borrows a `Book` |
| Aggregation | Has, but the part lives on its own | `Team` has `Player`s |
| Composition | Owns; the part dies with the whole | `ParkingLot` has `Floor`s |

### Common mistakes

- **Hashing on a field that changes.** Change it while the object is in a `set` and the object can't be found again.
- **Mutable class attributes.** The shared list from Step 2.
- **"Manager" classes that do everything** while the rest hold only data.

### In interviews

- Find the nouns in the requirements: most entities are there. Verbs become methods.
- Put each method on the class that has the data it needs: `spot.assign(vehicle)`, not `manager.assign(spot, vehicle)`.

### FastAPI connection

Keep Pydantic models at the edges (requests and responses) and domain classes in the middle. An `Order` with an `add_item()` rule shouldn't be your response model.

## Self-check

- [ ] Can I explain class attributes vs instance attributes, and the shared-list trap?
- [ ] Do I know what happens to `__hash__` when I define `__eq__`?
- [ ] Can I choose between a Pydantic model, a dataclass and a plain class?
- [ ] Can I tell an entity from a value object?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a product catalogue
2. Refactor dictionaries into classes
3. Build a deck of cards
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
