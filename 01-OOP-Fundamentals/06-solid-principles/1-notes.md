# SOLID Principles

**Phase 1 · Week 1 — Core OOPs Concepts** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**SOLID is five habits that keep code easy to change.** Most design patterns are one of these habits applied to a specific problem.

| | Principle | In plain words |
|---|---|---|
| **S** | Single responsibility | One class, one reason to change |
| **O** | Open/closed | Add behaviour with new code, not by editing old code |
| **L** | Liskov substitution | A child must work wherever its parent does |
| **I** | Interface segregation | Small interfaces, so nobody implements methods they don't need |
| **D** | Dependency inversion | Depend on interfaces, and receive the concrete class from outside |

## Start from what you know: a route that does everything

```python
@app.post("/orders")
def create_order(order: OrderIn, db: Session = Depends(get_db)):
    if order.coupon == "NEW10":                     # pricing rules
        order.total *= 0.9
    db.add(OrderRow(**order.model_dump()))          # storage
    db.commit()
    smtplib.SMTP("mail").sendmail("shop", order.email, "Thanks!")   # email
```

Pricing, storage and email all change this one function, for different reasons and at different times.

## S — Split by reason to change

```python
class OrderService:
    def __init__(self, pricing, repository, notifier):
        self._pricing = pricing
        self._repository = repository
        self._notifier = notifier

    def place(self, order):
        order.total = self._pricing.total(order)
        self._repository.save(order)
        self._notifier.order_placed(order)
```

`OrderService` now changes only when the *steps* of placing an order change. "One responsibility" doesn't mean "one method".

## O — Extend without editing

```python
class Discount(ABC):
    @abstractmethod
    def apply(self, total: int) -> int: ...

class PercentOff(Discount):
    def __init__(self, percent: int):
        self._percent = percent

    def apply(self, total: int) -> int:
        return total * (100 - self._percent) // 100
```

A new discount is a new class. An `if coupon == ...` chain means editing tested code each time.

## L — Keep the parent's promises

```python
class Bird:
    def fly(self) -> str:
        return "flying"

class Penguin(Bird):
    def fly(self) -> str:
        raise NotImplementedError       # ❌ breaks every caller of bird.fly()
```

The hierarchy is wrong: not all birds fly. Put `fly()` on a `FlyingBird` instead. A child also breaks the rule if it demands more than the parent (extra arguments, stricter input) or returns something weaker.

## I — Small interfaces

```python
class Machine(ABC):
    @abstractmethod
    def print(self, doc): ...
    @abstractmethod
    def scan(self): ...                 # ❌ a basic printer can't scan
```

Split it into `Printer` and `Scanner`. A multi-function device implements both.

## D — Receive, don't create

```python
class OrderService:
    def __init__(self):
        self._repository = PostgresRepository()     # ❌ stuck with Postgres, even in tests

class OrderService:
    def __init__(self, repository: OrderRepository):
        self._repository = repository               # ✅ anything that fits
```

You already do this: it's what `Depends()` is for.

**Check the core:** close this file, name the five principles, and give a one-line example of breaking each.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Smell → principle

| You see… | Probably breaking |
|---|---|
| A class called `Manager` or `Utils` with 15 methods | S |
| `if type == "a" … elif type == "b"` in several places | O |
| `raise NotImplementedError` in a subclass, or `isinstance` checks in callers | L |
| Empty methods written to satisfy an interface | I |
| `self.client = SomeClient()` inside `__init__` | D |

### Injection vs inversion

Dependency **injection** is the technique: pass the object in. Dependency **inversion** is the principle: both sides depend on an interface. Injecting a concrete `PostgresRepository` type is injection without inversion.

### Common mistakes

- **Applying all five everywhere.** An interface per class makes simple code hard to follow. Apply them where change is likely.
- **Splitting too far.** Ten classes with one line each is not better than one clear class.

### In interviews

- Name the principle when you make the choice: "Pricing is behind an interface, so a new vehicle type doesn't touch `ParkingLot`. That's open/closed."
- Expect "now add X". A good design answers with a new class.

### FastAPI connection

- **S:** thin routes that call services.
- **D:** `Depends()` supplies the implementation; `app.dependency_overrides` swaps it in tests.

## Self-check

- [ ] Can I name all five and give a violation of each?
- [ ] Can I explain Liskov without using the Penguin example?
- [ ] Can I explain injection vs inversion?
- [ ] Can I say when *not* to apply them?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the broken principles
2. Refactor a function that does everything
3. Build a notification rule engine
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
