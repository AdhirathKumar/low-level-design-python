"""Inheritance in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

# Demo 1 (Steps 1 and 2): override and extend.
class Vehicle:
    def __init__(self, number: str) -> None:
        self.number = number

    def wheels(self) -> int:
        return 4

    def describe(self) -> str:
        return f"{self.number} has {self.wheels()} wheels"


class Bike(Vehicle):
    def wheels(self) -> int:
        return 2


class Truck(Vehicle):
    def __init__(self, number: str, capacity: int) -> None:
        super().__init__(number)
        self.capacity = capacity

    def wheels(self) -> int:
        return 6

    def describe(self) -> str:
        return f"{super().describe()} and carries {self.capacity} kg"


# Demo 2 (Step 3): inheriting from list brings unwanted methods.
class LeakyStack(list):
    def push(self, item: object) -> None:
        self.append(item)


class Stack:
    def __init__(self) -> None:
        self._items: list[object] = []

    def push(self, item: object) -> None:
        self._items.append(item)

    def pop(self) -> object:
        return self._items.pop()


# Demo 3 (Going deeper): super() follows the MRO.
class A:
    def hi(self) -> str:
        return "A"


class B(A):
    def hi(self) -> str:
        return "B" + super().hi()


class C(A):
    def hi(self) -> str:
        return "C" + super().hi()


class D(B, C):
    pass


def main() -> None:
    print("Demo 1: one call, different behaviour per type")
    for vehicle in (Vehicle("CAR-1"), Bike("BIKE-1"), Truck("TRUCK-1", 9000)):
        print(f"  {vehicle.describe()}")

    print("\nDemo 2: a stack should not be a list")
    leaky = LeakyStack()
    leaky.push(1)
    leaky.insert(0, 99)
    print(f"  LeakyStack allowed insert(): {leaky}")
    print(f"  Stack has insert(): {hasattr(Stack(), 'insert')}")

    print("\nDemo 3: super() means 'next in the MRO'")
    print(f"  D().hi() = {D().hi()}")
    print(f"  MRO: {[cls.__name__ for cls in D.__mro__]}")


if __name__ == "__main__":
    main()
