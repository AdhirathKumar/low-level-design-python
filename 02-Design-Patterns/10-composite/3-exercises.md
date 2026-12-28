# Composite — Exercises

Step 3 of 4 · Notes: [1-notes.md](1-notes.md) · Example: [2-example.py](2-example.py) · Solutions: [4-solutions.py](4-solutions.py)

**Rules:**
- Do these **without looking at** the notes, the example or the solutions.
- Write your code in this topic's `practice/` folder, e.g. `practice/exercise_3.py`. Git ignores `practice/`, so your attempts never get committed.
- Check the solutions only after you've finished, or after you've been properly stuck for a while.
- **Tick Composite in the roadmap once you've done all four.**

---

## Exercise 1 — Spot the bugs in an organisation chart

*Tests: trees that go wrong.*

`headcount()` should count every person, and `total_salary()` should add up everyone's salary. Find **at least 3** problems.

```python
class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def total_salary(self):
        return self.salary

    def headcount(self):
        return 1

    def add(self, member):
        pass

class Manager(Employee):
    def __init__(self, name, salary, team=[]):
        super().__init__(name, salary)
        self.team = team

    def add(self, member):
        self.team.append(member)

    def total_salary(self):
        return sum(m.total_salary() for m in self.team)

    def headcount(self):
        return 1 + len(self.team)
```

> Hint: create two managers. Put a manager with a team under another one. Add someone to a plain `Employee`.

---

## Exercise 2 — Refactor type checks out of a pricing function

*Tests: moving an operation into the tree.*

```python
def price(item):
    if item["type"] == "product":
        return item["price"]
    elif item["type"] == "bundle":
        return sum(price(i) for i in item["items"]) * 90 // 100
    elif item["type"] == "gift_box":
        return sum(price(i) for i in item["items"]) + 50
```

Refactor so that:
1. Products, bundles and gift boxes share an interface with `price()`.
2. A bundle can contain gift boxes, and the other way round.
3. A new kind of container needs one new class.
4. The shared "holds items" code exists once.

---

## Exercise 3 — Build a permission system

*Tests: Composite with boolean rules.*

1. A `Rule` interface with `allows(user) -> bool`, where `user` is a dict.
2. Leaf rules: `HasRole(role)` and `MinAge(age)`.
3. Composite rules: `All(*rules)`, `Any(*rules)` and `Not(rule)`.
4. `describe()` on every rule returns readable text, such as `"(role=admin or (age>=18 and not role=banned))"`.
5. An `All` or `Any` with no rules is refused.

---

## Exercise 4 — Explain it aloud

*Answer each in under a minute, then compare with the model answers.*

1. What problem does Composite solve?
2. Should `add()` be on the leaf too? What's the trade-off?
3. How can a tree operation run forever, and how do you prevent it?
4. Name two LLD problems where you'd use Composite.
