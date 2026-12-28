"""Strategy in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from collections.abc import Callable


# Demo 1 (Steps 2 and 3): strategies as classes.
class FareStrategy(ABC):
    @abstractmethod
    def fare(self, km: int) -> int: ...


class Regular(FareStrategy):
    def fare(self, km: int) -> int:
        return 50 + km * 10


class Pool(FareStrategy):
    def fare(self, km: int) -> int:
        return 30 + km * 6


class Surge(FareStrategy):
    def __init__(self, base: FareStrategy, multiplier: int) -> None:
        self._base = base
        self._multiplier = multiplier

    def fare(self, km: int) -> int:
        return self._base.fare(km) * self._multiplier


class Ride:
    def __init__(self, km: int, pricing: FareStrategy) -> None:
        self._km = km
        self._pricing = pricing

    def total(self) -> int:
        return self._pricing.fare(self._km)


# Demo 2 (Step 4): strategies as functions.
Fare = Callable[[int], int]


def regular(km: int) -> int:
    return 50 + km * 10


def surge(multiplier: int, base: Fare) -> Fare:
    return lambda km: base(km) * multiplier


# Demo 3 (Going deeper): choose once, at the edge.
PRICING: dict[str, FareStrategy] = {"regular": Regular(), "pool": Pool()}


def main() -> None:
    print("Demo 1: same ride, different pricing")
    for pricing in (Regular(), Pool(), Surge(Regular(), 2)):
        print(f"  {type(pricing).__name__:<8} {Ride(10, pricing).total()}")

    print("\nDemo 2: the same with functions")
    print(f"  regular {regular(10)}, surge {surge(2, regular)(10)}")

    print("\nDemo 3: a registry turns user input into a strategy")
    print(f"  pool: {Ride(10, PRICING['pool']).total()}")


if __name__ == "__main__":
    main()
