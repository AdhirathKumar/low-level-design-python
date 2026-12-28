"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

from abc import ABC, abstractmethod


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. team=[] is one list shared by every manager.
#   2. Manager.total_salary() leaves out the manager's own salary.
#   3. headcount() counts only direct reports, not their teams.
#   4. Employee.add() silently ignores the member. Leaves shouldn't have it.
# ---------------------------------------------------------------------------
class Employee:
    def __init__(self, name: str, salary: int) -> None:
        self.name = name
        self.salary = salary

    def total_salary(self) -> int:
        return self.salary

    def headcount(self) -> int:
        return 1


class Manager(Employee):
    def __init__(self, name: str, salary: int) -> None:
        super().__init__(name, salary)
        self._team: list[Employee] = []

    def add(self, member: Employee) -> None:
        self._team.append(member)

    def total_salary(self) -> int:
        return self.salary + sum(m.total_salary() for m in self._team)

    def headcount(self) -> int:
        return 1 + sum(m.headcount() for m in self._team)


# ---------------------------------------------------------------------------
# Exercise 2: products and containers
# ---------------------------------------------------------------------------
class Item(ABC):
    @abstractmethod
    def price(self) -> int: ...


class Product(Item):
    def __init__(self, price: int) -> None:
        self._price = price

    def price(self) -> int:
        return self._price


class Container(Item):
    def __init__(self, *items: Item) -> None:
        self._items = items

    def price(self) -> int:
        return self.adjust(sum(item.price() for item in self._items))

    @abstractmethod
    def adjust(self, subtotal: int) -> int: ...


class Bundle(Container):
    def adjust(self, subtotal: int) -> int:
        return subtotal * 90 // 100


class GiftBox(Container):
    def adjust(self, subtotal: int) -> int:
        return subtotal + 50


# ---------------------------------------------------------------------------
# Exercise 3: permission rules
# ---------------------------------------------------------------------------
class Rule(ABC):
    @abstractmethod
    def allows(self, user: dict) -> bool: ...

    @abstractmethod
    def describe(self) -> str: ...


class HasRole(Rule):
    def __init__(self, role: str) -> None:
        self._role = role

    def allows(self, user: dict) -> bool:
        return user.get("role") == self._role

    def describe(self) -> str:
        return f"role={self._role}"


class MinAge(Rule):
    def __init__(self, age: int) -> None:
        self._age = age

    def allows(self, user: dict) -> bool:
        return user.get("age", 0) >= self._age

    def describe(self) -> str:
        return f"age>={self._age}"


class RuleGroup(Rule):
    word = ""

    def __init__(self, *rules: Rule) -> None:
        if not rules:
            raise ValueError("a group needs at least one rule")
        self._rules = rules

    def describe(self) -> str:
        return "(" + f" {self.word} ".join(rule.describe() for rule in self._rules) + ")"


class All(RuleGroup):
    word = "and"

    def allows(self, user: dict) -> bool:
        return all(rule.allows(user) for rule in self._rules)


class Any(RuleGroup):
    word = "or"

    def allows(self, user: dict) -> bool:
        return any(rule.allows(user) for rule in self._rules)


class Not(Rule):
    def __init__(self, rule: Rule) -> None:
        self._rule = rule

    def allows(self, user: dict) -> bool:
        return not self._rule.allows(user)

    def describe(self) -> str:
        return f"not {self._rule.describe()}"


def main() -> None:
    print("Exercise 1: the whole organisation")
    lead, head = Manager("Mira", 200), Manager("Asha", 300)
    lead.add(Employee("Ravi", 100))
    head.add(lead)
    assert head.headcount() == 3 and head.total_salary() == 600
    print(f"  {head.headcount()} people, {head.total_salary()} in salaries")

    print("\nExercise 2: nested containers")
    order = Bundle(Product(100), GiftBox(Product(200), Product(50)))
    assert order.price() == (100 + 200 + 50 + 50) * 90 // 100
    print(f"  price = {order.price()}")

    print("\nExercise 3: permission rules")
    rule = Any(HasRole("admin"), All(MinAge(18), Not(HasRole("banned"))))
    print(f"  {rule.describe()}")
    for user in ({"role": "admin"}, {"role": "user", "age": 20}, {"role": "banned", "age": 40}):
        print(f"  {user}: {rule.allows(user)}")
    try:
        All()
    except ValueError as error:
        print(f"  All(): blocked ({error})")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What problem does Composite solve?
   Code that works with trees doesn't need to ask "is this one thing or a
   group?". Both have the same interface, and groups pass the call to their
   children.

2. Should add() be on the leaf too?
   Putting it on the interface makes everything uniform, but leaves must
   raise an error or ignore it. I keep it on the composite only, so that
   misuse can't happen.

3. How can it run forever?
   If a node becomes its own descendant, recursion never reaches a leaf. I
   check in add() that the new node doesn't already contain the parent.

4. Two LLD problems?
   A file system, with files and folders, and an e-commerce cart with bundles
   that contain products or other bundles.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
