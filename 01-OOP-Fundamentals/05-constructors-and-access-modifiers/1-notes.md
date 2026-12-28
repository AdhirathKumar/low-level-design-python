# Constructors & Access Modifiers

**Phase 1 · Week 1 — Core OOPs Concepts** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**A constructor's job is to hand back an object that's ready to use and valid.** Access modifiers say who may touch what. Java enforces them with keywords; Python uses naming conventions.

You met `_name`, `__name` and `@property` in Encapsulation. This topic is mostly about constructors, plus the vocabulary interviewers use.

## Start from what you know: Pydantic builds valid objects

```python
class Booking(BaseModel):
    guest: str
    nights: int = Field(gt=0)

Booking(guest="Asha", nights=0)     # ❌ ValidationError: no half-valid object exists
```

Your plain classes should give the same guarantee.

## Step 1 — Validate in `__init__`

```python
class Booking:
    def __init__(self, guest: str, nights: int):
        if nights <= 0:
            raise ValueError("nights must be positive")
        self.guest = guest
        self.nights = nights
```

If `__init__` raises, the caller never gets an object. Avoid designs where callers must remember to call `setup()` afterwards.

## Step 2 — Alternative constructors

Java has constructor overloading: several constructors with different parameters. Python has one `__init__`, so use **class methods with clear names**:

```python
from datetime import date

class Booking:
    def __init__(self, guest: str, start: date, nights: int):
        self.guest, self.start, self.nights = guest, start, nights

    @classmethod
    def from_dates(cls, guest: str, start: date, end: date) -> "Booking":
        return cls(guest, start, (end - start).days)

    @classmethod
    def from_dict(cls, data: dict) -> "Booking":
        return cls(data["guest"], date.fromisoformat(data["start"]), data["nights"])
```

You've used these already: `datetime.fromisoformat()` and Pydantic's `model_validate()`. Use `cls(...)` rather than `Booking(...)`, so that subclasses get their own type back.

## Step 3 — Access modifiers, translated

| Java | Meaning | Python |
|---|---|---|
| `public` | Anyone | `name` |
| `protected` | The class and its subclasses | `_name` (convention) |
| `private` | This class only | `_name`, or `__name` to avoid clashes in subclasses |
| `final` field | Set once | `@property` with no setter, or a frozen dataclass |

In an interview, say it out loud: "I'm using a leading underscore, which is Python's convention for non-public."

## Which tool when

| You want… | Use |
|---|---|
| Rules checked at creation | Checks in `__init__` or `__post_init__` |
| Another way to build the object | `@classmethod` named `from_…` |
| Many optional settings | Keyword-only arguments: `def __init__(self, *, retries=3)` |
| To control *whether* an object is created | `__new__` (rare) |

**Check the core:** close this file and write a class with a validating `__init__` and one `from_…` constructor.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### `__new__` creates, `__init__` sets up

`Booking(...)` first calls `__new__`, which creates the object, then `__init__`, which fills it in. You'd override `__new__` to return an existing object, as in Singleton, or to subclass an immutable type such as `str`. If `__new__` returns an existing object, **`__init__` still runs again on it**.

### Default arguments are created once

```python
def add(self, tags=[]): ...                 # ❌ one list for every call
def log(self, when=datetime.now()): ...     # ❌ fixed when the class is defined
```

Use `None` and create the value inside.

### Keep constructors light

Opening connections or calling APIs in `__init__` makes the class slow to create and hard to test. Take the ready-made client as an argument: that's dependency injection.

### Common mistakes

- **Calling an overridable method from `__init__`.** The subclass's version can run before the subclass has set its attributes.
- **Boolean flags that change the object's nature:** `User("a", True, False)`. Use named constructors: `User.admin("a")`.

### In interviews

- Pass dependencies in through the constructor: `ParkingLot(floors, pricing)`.
- Interviewers from a Java background may ask about constructor overloading. Answer with `@classmethod`.

### FastAPI connection

`Depends(get_service)` calls a function that builds the object and its dependencies. Creation lives in one place, and your classes simply receive what they need.

## Self-check

- [ ] Can I explain why an object should be valid as soon as it exists?
- [ ] Can I write a `from_…` constructor, and say why it uses `cls`?
- [ ] Can I translate `public`, `protected` and `private` into Python?
- [ ] Do I know what `__new__` does and when it's useful?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in a session class
2. Refactor a constructor full of flags
3. Build an IP address class
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
