# Strategy

**Phase 2 · Week 4 — Behavioral Patterns** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Strategy puts interchangeable algorithms behind one interface, so you can swap *how* something is done.** It's the pattern you'll use most in LLD rounds.

## Start from what you know: `sorted(key=...)`

```python
sorted(users, key=lambda u: u.name)
sorted(users, key=lambda u: u.age)
```

`sorted` does the sorting; you supply the part that varies. That function is a strategy.

## Step 1 — The problem

```python
def fare(kind: str, km: int) -> int:
    if kind == "regular":
        return 50 + km * 10
    elif kind == "surge":
        return (50 + km * 10) * 2
    elif kind == "pool":
        return 30 + km * 6
```

Each new pricing rule edits this function, and tests cover all the branches together.

## Step 2 — One class per algorithm

```python
class FareStrategy(ABC):
    @abstractmethod
    def fare(self, km: int) -> int: ...

class Regular(FareStrategy):
    def fare(self, km: int) -> int:
        return 50 + km * 10

class Surge(FareStrategy):
    def __init__(self, base: FareStrategy, multiplier: int):
        self._base = base                     # strategies can hold others
        self._multiplier = multiplier

    def fare(self, km: int) -> int:
        return self._base.fare(km) * self._multiplier
```

## Step 3 — The context uses whichever it's given

```python
class Ride:
    def __init__(self, km: int, pricing: FareStrategy):
        self._km = km
        self._pricing = pricing

    def total(self) -> int:
        return self._pricing.fare(self._km)

Ride(10, Regular()).total()                   # 150
Ride(10, Surge(Regular(), 2)).total()         # 300
```

## Step 4 — The Python shortcut: a function

A strategy with one method and no settings can be a plain function:

```python
def regular(km: int) -> int:
    return 50 + km * 10

def surge(multiplier: int, base):
    return lambda km: base(km) * multiplier

fare = surge(2, regular)
fare(10)                                      # 300
```

| Use a class when… | Use a function when… |
|---|---|
| It has settings, state or several methods | It's one stateless operation |
| The interviewer wants the textbook version | You're writing everyday Python |

**Check the core:** close this file and write a `Cart` with two discount strategies, as classes and then as functions.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### Choosing the strategy

Strategy removes the `if` from the algorithm, but something must still choose. Do it once, at the edge: a registry `dict` from an enum to a strategy.

### Strategy vs State

They have the same structure.

- **Strategy:** the *caller* chooses, and the strategies don't know about each other.
- **State:** the object *changes its own* state, and the states know which comes next.

### Give strategies what they need

Pass the data as arguments (`fare(km)`), not the whole context. If one strategy needs more, pass a small object such as `Trip(km, minutes, city)`.

### Common mistakes

- **State in a shared strategy.** One strategy used by many rides must not remember a ride.
- **Ten strategies that differ by one number.** Use one class with a parameter.

### In interviews

- Pricing, spot allocation, driver matching, split types, eviction policies: most "this rule may change" requirements want a Strategy.
- Say "I'll make pricing a strategy because the rules will change". It answers the "now add X" follow-up before it's asked.

### FastAPI connection

`Depends(get_pricing)` injects a strategy, and `app.dependency_overrides` swaps in a fixed one for tests.

## Self-check

- [ ] Can I spot a Strategy requirement in a problem statement?
- [ ] Can I write it with classes and with functions?
- [ ] Can I explain Strategy vs State?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in delivery pricing
2. Refactor a sorting and filtering function
3. Build a password checker
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
