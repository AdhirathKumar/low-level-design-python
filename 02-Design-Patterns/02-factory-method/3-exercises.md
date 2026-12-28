# Factory Method — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Factory Method in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in a vehicle factory

*Tests: factories that share state or hide errors.*

Every call should return a new vehicle of the right type. Find **at least 3** problems.

```python
class Vehicle:
    def __init__(self):
        self.passengers = []

class Car(Vehicle):
    seats = 4

class Bike(Vehicle):
    seats = 1

class VehicleFactory:
    _vehicles = {"car": Car(), "bike": Bike()}

    def create(self, kind):
        return self._vehicles.get(kind)

def book(kind, passenger):
    vehicle = VehicleFactory().create(kind)
    if isinstance(vehicle, Bike) and vehicle.passengers:
        raise ValueError("bike is full")
    vehicle.passengers.append(passenger)
    return vehicle
```

> Hint: book two bikes for two different people. Then book a `"truck"`, and read the error message.

---

## Exercise 2 — Refactor repeated creation logic

*Tests: pulling a factory out of duplicated code.*

```python
import json

def load_config(path, text):
    if path.endswith(".json"):
        return json.loads(text)
    elif path.endswith(".env"):
        return dict(line.split("=", 1) for line in text.splitlines() if line)
    raise ValueError(path)

def validate_config(path, text):
    if path.endswith(".json"):
        return "port" in json.loads(text)
    elif path.endswith(".env"):
        return "port" in dict(line.split("=", 1) for line in text.splitlines() if line)
    raise ValueError(path)
```

Refactor so that:
1. Each format is a parser class behind an interface.
2. The choice by file extension happens in one place.
3. Adding `.ini` means writing one class and registering it. Use a `@register(".ini")` decorator.
4. Both functions still work with the same arguments.

---

## Exercise 3 — Build a level generator

*Tests: the textbook Factory Method.*

1. `Enemy` has a `name` and `hp`. Write `Goblin` (30 hp), `Orc` (80 hp) and `Dragon` (300 hp).
2. An abstract `Level` has `start(count)`, which creates `count` enemies through a factory method `create_enemy(index)` and returns them.
3. `ForestLevel` creates only goblins.
4. `CaveLevel` creates orcs, but every third enemy is a goblin.
5. `BossLevel` creates one dragon first, then orcs.
6. `start()` is written once, in `Level`, and no level overrides it.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does a factory solve?
2. What's the difference between a simple factory and Factory Method?
3. How does a factory support the open/closed principle?
4. When is a factory unnecessary?
