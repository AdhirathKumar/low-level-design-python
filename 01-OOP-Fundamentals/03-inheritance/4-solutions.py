"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. raises = [] is a class attribute, so every employee shares one list.
#   2. Manager.__init__ never calls super().__init__(), so name and salary
#      don't exist and yearly_pay() crashes.
#   3. Contractor.yearly_pay() needs an extra argument, so it can't be used
#      where an Employee is expected: Payroll.total() crashes.
#   4. Payroll inherits from list, so anything can be added to it, even text.
# ---------------------------------------------------------------------------
class Employee:
    def __init__(self, name: str, salary: int) -> None:
        self.name = name
        self.salary = salary
        self.raises: list[int] = []

    def give_raise(self, amount: int) -> None:
        self.raises.append(amount)
        self.salary += amount

    def yearly_pay(self) -> int:
        return self.salary * 12


class Manager(Employee):
    def __init__(self, name: str, salary: int, team: list[Employee]) -> None:
        super().__init__(name, salary)
        self.team = list(team)


class Contractor(Employee):
    def __init__(self, name: str, salary: int, months: int) -> None:
        super().__init__(name, salary)
        self._months = months  # set once, so yearly_pay() keeps its signature

    def yearly_pay(self) -> int:
        return self.salary * self._months


class Payroll:
    def __init__(self) -> None:
        self._employees: list[Employee] = []

    def add(self, employee: Employee) -> None:
        self._employees.append(employee)

    def total(self) -> int:
        return sum(e.yearly_pay() for e in self._employees)


# ---------------------------------------------------------------------------
# Exercise 2: a coffee has add-ons
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class AddOn:
    name: str
    price: int


MILK = AddOn("milk", 20)
SUGAR = AddOn("sugar", 10)


@dataclass
class Coffee:
    add_ons: list[AddOn] = field(default_factory=list)
    BASE_PRICE = 100  # no annotation, so this is a class constant, not a field

    def cost(self) -> int:
        return self.BASE_PRICE + sum(a.price for a in self.add_ons)


# ---------------------------------------------------------------------------
# Exercise 3: shapes
# ---------------------------------------------------------------------------
class Shape(ABC):
    @abstractmethod
    def area(self) -> float: ...

    @abstractmethod
    def perimeter(self) -> float: ...

    def describe(self) -> str:
        return f"{type(self).__name__}: area={self.area():.2f}, perimeter={self.perimeter():.2f}"


class Rectangle(Shape):
    def __init__(self, width: float, height: float) -> None:
        if width <= 0 or height <= 0:
            raise ValueError("dimensions must be positive")
        self._width = width
        self._height = height

    @property
    def width(self) -> float:
        return self._width

    @property
    def height(self) -> float:
        return self._height

    def area(self) -> float:
        return self._width * self._height

    def perimeter(self) -> float:
        return 2 * (self._width + self._height)


class Square(Rectangle):
    def __init__(self, side: float) -> None:
        super().__init__(side, side)


class Circle(Shape):
    def __init__(self, radius: float) -> None:
        if radius <= 0:
            raise ValueError("radius must be positive")
        self._radius = radius

    def area(self) -> float:
        return math.pi * self._radius ** 2

    def perimeter(self) -> float:
        return 2 * math.pi * self._radius


def largest(shapes: list[Shape]) -> Shape:
    return max(shapes, key=lambda shape: shape.area())


def main() -> None:
    print("Exercise 1: a payroll with every employee type")
    asha, ravi = Employee("Asha", 100), Employee("Ravi", 100)
    asha.give_raise(10)
    assert ravi.raises == []
    payroll = Payroll()
    for employee in (asha, ravi, Manager("Mira", 200, [asha]), Contractor("Dev", 100, 3)):
        payroll.add(employee)
    assert payroll.total() == 110 * 12 + 100 * 12 + 200 * 12 + 300
    print(f"  total = {payroll.total()}")

    print("\nExercise 2: any combination of add-ons")
    assert [Coffee(a).cost() for a in ([], [MILK], [SUGAR], [MILK, SUGAR])] == [100, 120, 110, 130]
    print(f"  double milk = {Coffee([MILK, MILK]).cost()}")

    print("\nExercise 3: shapes")
    shapes: list[Shape] = [Rectangle(2, 3), Square(3), Circle(1)]
    for shape in shapes:
        print(f"  {shape.describe()}")
    assert isinstance(largest(shapes), Square)
    try:
        Square(-1)
    except ValueError as error:
        print(f"  Square(-1): blocked ({error})")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. What is polymorphism?
   Calling the same method on different types and getting each type's own
   behaviour. In chess, the board asks any Piece for its legal moves and
   never checks whether it's a King or a Rook.

2. Why "prefer composition over inheritance"?
   Inheritance ties the child to everything in the parent and is fixed when
   the class is written. Composition uses only what it needs, can be swapped
   at runtime, and avoids a class per combination. I still use inheritance
   for a true "is a" relationship.

3. What does super() call with multiple inheritance?
   The next class in the object's MRO, which may be a sibling rather than the
   parent. In a diamond D(B, C), super() inside B calls C.

4. Why is Square(Rectangle) safe only with fixed dimensions?
   A changeable Rectangle promises that setting the width leaves the height
   alone. A Square can't keep that promise. With nothing to set, everything a
   Rectangle promises stays true for a Square.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
