# Inheritance — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Inheritance in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an employee hierarchy

*Tests: recognizing broken inheritance.*

Find **at least 4** problems. Two of them crash; the others give wrong results or a bad design.

```python
class Employee:
    raises = []

    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def give_raise(self, amount):
        self.raises.append(amount)
        self.salary += amount

    def yearly_pay(self):
        return self.salary * 12

class Manager(Employee):
    def __init__(self, name, salary, team):
        self.team = team

class Contractor(Employee):
    def yearly_pay(self, months):
        return self.salary * months

class Payroll(list):
    def total(self):
        return sum(e.yearly_pay() for e in self)
```

> Hint: give one employee a raise and look at another. Then put one of each type into a `Payroll`.

---

## Exercise 2 — Refactor a class explosion

*Tests: replacing inheritance with composition.*

```python
class Coffee:
    def cost(self): return 100

class CoffeeWithMilk(Coffee):
    def cost(self): return 120

class CoffeeWithSugar(Coffee):
    def cost(self): return 110

class CoffeeWithMilkAndSugar(Coffee):
    def cost(self): return 130
```

Refactor so that:
1. Any combination of add-ons works, including double milk.
2. A new add-on needs no new `Coffee` class.
3. The four combinations above still cost the same.

---

## Exercise 3 — Build a shape hierarchy

*Tests: using inheritance where it fits.*

1. An abstract `Shape` with abstract `area()` and `perimeter()`.
2. A normal `describe()` on `Shape`, e.g. `"Rectangle: area=6.00, perimeter=10.00"`, written once and never overridden.
3. `Rectangle(width, height)` and `Circle(radius)`. All dimensions must be positive.
4. `Square(side)` inherits from `Rectangle` and adds only a constructor. Dimensions can't change after creation.
5. A function `largest(shapes)` that returns the shape with the biggest area, with no `isinstance` checks.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What is polymorphism? Give an example from an LLD problem.
2. Why do people say "prefer composition over inheritance"?
3. What does `super()` actually call when there's multiple inheritance?
4. In Exercise 3, why is `Square` inheriting from `Rectangle` safe only because the dimensions can't change?
