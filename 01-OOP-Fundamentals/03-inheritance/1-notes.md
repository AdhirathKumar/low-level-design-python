# Inheritance

**Phase 1 · Week 1 — Core OOPs Concepts** · Step 1 of 4 · Next: [2-example.py](2-example.py) → [3-exercises.md](3-exercises.md) → [4-solutions.py](4-solutions.py)

## The short version

**Inheritance lets a class start from another class and change or add only what's different.** The child *is a* kind of the parent, so it must work anywhere the parent does.

It's also the most overused OOP tool. Half of learning it is knowing when to use composition instead.

## Start from what you know: Pydantic schemas

```python
class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):      # email + password
    password: str

class UserRead(UserBase):        # email + id
    id: int
```

`UserCreate` gets `email` for free. That's inheriting *data*. In LLD you mostly inherit *behaviour*.

## Step 1 — Inherit and override

```python
class Vehicle:
    def __init__(self, number: str):
        self.number = number

    def wheels(self) -> int:
        return 4

    def describe(self) -> str:
        return f"{self.number} has {self.wheels()} wheels"

class Bike(Vehicle):
    def wheels(self) -> int:     # override
        return 2

Bike("KA-01").describe()         # 'KA-01 has 2 wheels'
```

`describe()` lives in the parent but calls the child's `wheels()`. Python always looks up the method on the actual object. That's **polymorphism**: one call, different behaviour per type.

## Step 2 — `super()`: extend instead of replace

```python
class Truck(Vehicle):
    def __init__(self, number: str, capacity: int):
        super().__init__(number)      # let the parent set up its part
        self.capacity = capacity
```

Forget `super().__init__()` and `self.number` never exists. The error shows up later, in `describe()`.

## Step 3 — Ask "is it really a…?"

```python
class Stack(list):               # a stack is NOT a list
    def push(self, item):
        self.append(item)

s = Stack()
s.push(1); s.push(2)
s.insert(0, 99)                  # allowed: list's methods all came along
```

You wanted `push` and `pop`; you inherited everything in `list`. Use **composition**: hold a list instead of being one.

```python
class Stack:
    def __init__(self):
        self._items = []         # has a list

    def push(self, item):
        self._items.append(item)

    def pop(self):
        return self._items.pop()
```

## Which tool when

| Situation | Use |
|---|---|
| "X is a Y", and X works everywhere Y does | Inheritance |
| "X has a Y" or "X uses a Y" | Composition |
| Behaviour that varies in more than one way | Composition, one object per variation |
| A small reusable add-on, like `to_json()` | A mixin |

**Check the core:** close this file, write a parent whose method calls an overridden one, then explain why `Stack(list)` is a bad idea.

---

## Going deeper

*Optional on a first read. The exercises use these, so come back before doing them.*

### The class explosion

With `DieselCar`, `ElectricCar`, `DieselTruck` and `ElectricTruck`, every new engine means one class per vehicle. Give `Vehicle` an `engine` object and you write 2 + 2 classes instead of 2 × 2.

### Multiple inheritance and the MRO

```python
class A:
    def hi(self): return "A"
class B(A):
    def hi(self): return "B" + super().hi()
class C(A):
    def hi(self): return "C" + super().hi()
class D(B, C):
    pass

D().hi()                         # 'BCA'
D.__mro__                        # D, B, C, A, object
```

The **method resolution order** is the list Python searches, left to right. `super()` means "next in that list", not "my parent": inside `B`, it called `C`.

### Mixins

A mixin is a small class that adds one ability and isn't used alone: `class User(JsonMixin, Model)`. Put mixins before the main base class.

### Common mistakes

- **Inheriting to reuse code** when there's no "is a" relationship.
- **A child that breaks the parent's promises,** like a `Penguin.fly()` that raises. That's the Liskov principle, covered in SOLID.
- **Deep hierarchies.** Past two or three levels, nobody can tell which method runs.

### In interviews

- Keep hierarchies shallow: an abstract `Piece` with `King`, `Queen` and so on is fine.
- Say "I prefer composition here because pricing and vehicle type vary independently."

### FastAPI connection

Schema inheritance is common and safe because it's only data. Be careful with "base service" classes that every service inherits: pass shared helpers in through `Depends` instead.

## Self-check

- [ ] Can I explain polymorphism using a parent method that calls an overridden one?
- [ ] Do I know what breaks when `super().__init__()` is missing?
- [ ] Can I say why composition is often the better choice?
- [ ] Can I work out the MRO of a small diamond?

---

## Exercises

Four exercises, from easier to harder: [3-exercises.md](3-exercises.md)

1. Spot the bugs in an employee hierarchy
2. Refactor a class explosion
3. Build a shape hierarchy
4. Explain it aloud

Solutions: [4-solutions.py](4-solutions.py). Check them only after trying.
