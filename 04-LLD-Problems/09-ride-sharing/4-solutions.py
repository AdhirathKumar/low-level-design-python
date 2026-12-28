"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import math
import random
from abc import ABC, abstractmethod
from collections import defaultdict
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. d.x - x without abs() prefers drivers far to the left.
#   2. The nearest driver is chosen before checking who's free, so a request
#      fails although other drivers are available.
#   3. cancel() doesn't free the driver, who is then lost for good.
#   4. Any status can follow any other: a cancelled trip can be completed.
#   5. Checking and setting `free` isn't one step (see the example's
#      try_reserve).
# ---------------------------------------------------------------------------
class Driver:
    def __init__(self, name: str, x: int) -> None:
        self.name, self.x, self.free = name, x, True


class Trip:
    _NEXT = {"accepted": {"started", "cancelled"}, "started": {"completed"}}

    def __init__(self, rider: str, driver: Driver) -> None:
        self.rider = rider
        self.driver = driver
        self.status = "accepted"

    def move_to(self, status: str) -> None:
        if status not in self._NEXT.get(self.status, set()):
            raise ValueError(f"can't go from {self.status} to {status}")
        self.status = status
        if status in ("completed", "cancelled"):
            self.driver.free = True


class Rides:
    def __init__(self, drivers: list[Driver]) -> None:
        self._drivers = drivers

    def request(self, rider: str, x: int) -> Trip:
        free = [driver for driver in self._drivers if driver.free]
        if not free:
            raise LookupError("no driver available")
        best = min(free, key=lambda d: abs(d.x - x))
        best.free = False
        return Trip(rider, best)


# ---------------------------------------------------------------------------
# Exercise 2: every rule adds one line, based on the total so far
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Rate:
    base: int
    per_km: int
    per_minute: int

    def price(self, km: int, minutes: int) -> int:
        return self.base + self.per_km * km + self.per_minute * minutes


RATES = {"bike": Rate(20, 5, 1), "auto": Rate(30, 9, 1), "sedan": Rate(60, 14, 2)}


class FareRule(ABC):
    label: str

    @abstractmethod
    def change(self, total: int) -> int:
        """How much to add to (or take off) the total so far."""


class Multiply(FareRule):
    def __init__(self, label: str, percent: int) -> None:
        self.label, self._percent = label, percent

    def change(self, total: int) -> int:
        return total * self._percent // 100 - total


class FlatOff(FareRule):
    def __init__(self, amount: int) -> None:
        self.label, self._amount = f"{amount} off", amount

    def change(self, total: int) -> int:
        return -min(self._amount, total)


class HalfOff(FareRule):
    def __init__(self, at_most: int) -> None:
        self.label, self._at_most = "half price", at_most

    def change(self, total: int) -> int:
        return -min(total // 2, self._at_most)


class MinimumFare(FareRule):
    label = "minimum fare"

    def __init__(self, minimum: int) -> None:
        self._minimum = minimum

    def change(self, total: int) -> int:
        return max(0, self._minimum - total)


def breakdown(kind: str, km: int, minutes: int, rules: list[FareRule]) -> list[tuple[str, int]]:
    lines = [(f"{kind}, {km} km, {minutes} min", RATES[kind].price(km, minutes))]
    for rule in rules:
        if change := rule.change(sum(amount for _, amount in lines)):
            lines.append((rule.label, change))
    return lines


def total(lines: list[tuple[str, int]]) -> int:
    return sum(amount for _, amount in lines)


# ---------------------------------------------------------------------------
# Exercise 3: a grid of cells, searched ring by ring from the centre
# ---------------------------------------------------------------------------
Cell = tuple[int, int]


class DriverGrid:
    def __init__(self, cell_size: float) -> None:
        self._size = cell_size
        self._positions: dict[str, tuple[float, float]] = {}
        self._cells: defaultdict[Cell, set[str]] = defaultdict(set)
        self.examined = 0

    def _cell(self, x: float, y: float) -> Cell:
        return math.floor(x / self._size), math.floor(y / self._size)

    def update(self, driver: str, x: float, y: float) -> None:
        self.remove(driver)
        self._positions[driver] = (x, y)
        self._cells[self._cell(x, y)].add(driver)

    def remove(self, driver: str) -> None:
        position = self._positions.pop(driver, None)
        if position is not None:
            cell = self._cell(*position)
            self._cells[cell].discard(driver)
            if not self._cells[cell]:
                del self._cells[cell]

    def _ring(self, centre: Cell, radius: int) -> list[Cell]:
        """Cells exactly `radius` steps away from the centre."""
        cx, cy = centre
        span = range(-radius, radius + 1)
        return [(cx + dx, cy + dy) for dx in span for dy in span if max(abs(dx), abs(dy)) == radius]

    def nearest(self, x: float, y: float, count: int, max_distance: float) -> list[str]:
        found: list[tuple[float, str]] = []
        radius = 0
        while True:
            # Everything in this ring is at least this far away.
            closest_possible = max(0, radius - 1) * self._size
            enough = len(found) >= count and sorted(found)[count - 1][0] <= closest_possible
            if enough or closest_possible > max_distance:
                break
            for cell in self._ring(self._cell(x, y), radius):
                for driver in self._cells.get(cell, ()):
                    self.examined += 1
                    distance = math.dist((x, y), self._positions[driver])
                    if distance <= max_distance:
                        found.append((distance, driver))
            radius += 1
        return [driver for _, driver in sorted(found)[:count]]


def main() -> None:
    print("Exercise 1: nearest free driver, clean cancellation")
    left, right = Driver("left", 0), Driver("right", 9)
    rides = Rides([left, right])
    trip = rides.request("asha", 8)
    assert trip.driver is right and rides.request("ravi", 8).driver is left
    trip.move_to("cancelled")
    assert right.free
    try:
        trip.move_to("completed")
    except ValueError as error:
        print(f"  {error}")

    print("\nExercise 2: a fare with a breakdown")
    rules = [Multiply("night", 125), Multiply("surge", 150), FlatOff(50)]
    lines = breakdown("sedan", 10, 20, rules)
    expected = (60 + 140 + 40) * 125 // 100 * 150 // 100 - 50
    assert total(lines) == expected
    for label, amount in lines:
        print(f"  {label:<22} {amount:>5}")
    assert total(breakdown("auto", 10, 0, [HalfOff(at_most=100)])) == 60
    assert total(breakdown("bike", 1, 1, [FlatOff(50), MinimumFare(25)])) == 25

    print("\nExercise 3: driver grid against a full scan")
    rng, grid, drivers = random.Random(3), DriverGrid(cell_size=5), {}
    for number in range(2000):
        name = f"d{number}"
        grid.update(name, rng.uniform(0, 100), rng.uniform(0, 100))
        drivers[name] = (rng.uniform(0, 100), rng.uniform(0, 100))
        grid.update(name, *drivers[name])  # everyone moves once
    for _ in range(50):
        x, y = rng.uniform(0, 100), rng.uniform(0, 100)
        scan = sorted((math.dist((x, y), position), name) for name, position in drivers.items())
        assert grid.nearest(x, y, count=5, max_distance=20) == [name for d, name in scan[:5] if d <= 20]
    print(f"  same results; {grid.examined // 50} of 2000 drivers examined per search")
    grid.remove("d0")
    assert "d0" not in grid.nearest(*drivers["d0"], count=5, max_distance=20)


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. How do you match?
   Find available drivers near the pickup point, rank them with a strategy
   such as nearest first, and offer the trip in that order. If a driver
   declines or doesn't answer in time, the next one is asked.

2. Two riders, one driver?
   Reserving is an atomic check-and-set on the driver. One request wins, and
   the other moves on to its next candidate. Across servers I'd use an atomic
   operation in Redis or a conditional database update.

3. Which patterns?
   Strategy for matching and fares, because the rules change. State, as a
   transition table, for the trip. Observer for notifications. RideService is
   the facade.

4. Ten million users?
   That's the HLD part. Location updates go to a separate service with a geo
   index, split by city. Matching reads from it, reservations need a shared
   atomic store, and events go through a message broker. The trip's states
   and the strategies stay the same.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
