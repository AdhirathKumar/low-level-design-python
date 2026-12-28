"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import math
import threading
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass
from enum import IntEnum


class Size(IntEnum):
    BIKE = 1
    CAR = 2
    TRUCK = 3


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. spot.size == size: a car can't use a free truck spot.
#   2. park() returns None when the lot is full. Callers won't notice.
#   3. leave() doesn't remove the ticket. Using it again frees the spot while
#      another vehicle is in it.
#   4. A stay of less than an hour is free, because started hours aren't
#      rounded up.
#   5. No lock: two gates can take the same spot.
#   Also: once leave() removes tickets, len(self.tickets) + 1 would repeat
#   ids, so use a counter; and the same vehicle can park twice.
# ---------------------------------------------------------------------------
class LotFull(Exception):
    pass


class InvalidTicket(Exception):
    pass


@dataclass(frozen=True)
class Spot:
    floor: int
    number: int
    size: Size


class Lot:
    RATE = 30

    def __init__(self, spots: list[Spot]) -> None:
        self._free = list(spots)
        self._tickets: dict[int, tuple[Spot, float]] = {}
        self._next_id = 1
        self._lock = threading.Lock()

    def park(self, size: Size, hour: float) -> int:
        with self._lock:
            fitting = [spot for spot in self._free if spot.size >= size]
            if not fitting:
                raise LotFull
            spot = min(fitting, key=lambda s: (s.size, s.floor, s.number))
            self._free.remove(spot)
            ticket, self._next_id = self._next_id, self._next_id + 1
            self._tickets[ticket] = (spot, hour)
            return ticket

    def leave(self, ticket: int, hour: float) -> int:
        with self._lock:
            if ticket not in self._tickets:
                raise InvalidTicket(ticket)
            spot, start = self._tickets.pop(ticket)
            self._free.append(spot)
        return max(1, math.ceil(hour - start)) * self.RATE


# ---------------------------------------------------------------------------
# Exercise 2: base prices, wrapped by adjustments (Strategy + Decorator)
# ---------------------------------------------------------------------------
class Price(ABC):
    @abstractmethod
    def fee(self, hours: int) -> int: ...


class PerHour(Price):
    def __init__(self, rate: int) -> None:
        self._rate = rate

    def fee(self, hours: int) -> int:
        return hours * self._rate


class LongStay(Price):
    """The normal rate up to a limit, then a cheaper one."""

    def __init__(self, rate: int, limit: int, later_rate: int) -> None:
        self._rate, self._limit, self._later_rate = rate, limit, later_rate

    def fee(self, hours: int) -> int:
        normal = min(hours, self._limit)
        return normal * self._rate + (hours - normal) * self._later_rate


class Percent(Price):
    """150 for a weekend charge, 90 for a member discount."""

    def __init__(self, base: Price, percent: int) -> None:
        self._base, self._percent = base, percent

    def fee(self, hours: int) -> int:
        return self._base.fee(hours) * self._percent // 100


class DailyMaximum(Price):  # the new requirement: one new class
    def __init__(self, base: Price, maximum: int) -> None:
        self._base, self._maximum = base, maximum

    def fee(self, hours: int) -> int:
        full_days, rest = divmod(hours, 24)
        return full_days * self._maximum + min(self._base.fee(rest), self._maximum)


BASE_PRICES: dict[str, Price] = {"bike": PerHour(10), "car": LongStay(30, limit=5, later_rate=20)}


def pricing(kind: str, weekend: bool, member: bool) -> Price:
    if kind not in BASE_PRICES:
        raise ValueError(f"no price for {kind!r}")
    price = BASE_PRICES[kind]
    if weekend:
        price = Percent(price, 150)
    if member:
        price = Percent(price, 90)
    return price


# ---------------------------------------------------------------------------
# Exercise 3: allocation strategies
# ---------------------------------------------------------------------------
class AllocationStrategy(ABC):
    def choose(self, free_spots: set[Spot], size: Size) -> Spot | None:
        fitting = [spot for spot in free_spots if spot.size >= size]
        return self._pick(fitting) if fitting else None

    @abstractmethod
    def _pick(self, fitting: list[Spot]) -> Spot: ...


class Nearest(AllocationStrategy):
    def _pick(self, fitting: list[Spot]) -> Spot:
        return min(fitting, key=lambda s: (s.floor, s.number))


class BestFit(AllocationStrategy):
    def _pick(self, fitting: list[Spot]) -> Spot:
        return min(fitting, key=lambda s: (s.size, s.floor, s.number))


class SpreadOut(AllocationStrategy):
    def _pick(self, fitting: list[Spot]) -> Spot:
        per_floor = Counter(spot.floor for spot in fitting)
        return min(fitting, key=lambda s: (-per_floor[s.floor], s.floor, s.number))


class Floors:
    def __init__(self, spots: list[Spot], strategy: AllocationStrategy) -> None:
        self._all = frozenset(spots)
        self._free = set(spots)
        self._strategy = strategy
        self._lock = threading.Lock()

    def take(self, size: Size) -> Spot:
        with self._lock:
            spot = self._strategy.choose(self._free, size)
            if spot is None:
                raise LotFull
            self._free.remove(spot)
            return spot

    def release(self, spot: Spot) -> None:
        with self._lock:
            if spot not in self._all or spot in self._free:
                raise ValueError(f"{spot} isn't taken")
            self._free.add(spot)


def main() -> None:
    print("Exercise 1: a car in a truck spot, a minimum fee, single-use tickets")
    lot = Lot([Spot(1, 1, Size.TRUCK)])
    ticket = lot.park(Size.CAR, hour=9)
    try:
        lot.park(Size.CAR, hour=9)
    except LotFull:
        print("  second car: lot full")
    assert lot.leave(ticket, hour=9.2) == 30
    try:
        lot.leave(ticket, hour=10)
    except InvalidTicket as error:
        print(f"  ticket {error} used twice: refused")

    print("\nExercise 2: composed prices")
    assert pricing("car", False, False).fee(7) == 190
    assert pricing("car", True, True).fee(7) == 190 * 150 // 100 * 90 // 100
    assert pricing("bike", False, True).fee(3) == 27
    capped = DailyMaximum(BASE_PRICES["car"], maximum=250)
    assert capped.fee(24) == 250 and capped.fee(25) == 280
    print(f"  7 h: {capped.fee(7)}, 20 h: {capped.fee(20)}, 25 h: {capped.fee(25)}")

    print("\nExercise 3: allocation strategies")
    spots = [Spot(1, 1, Size.TRUCK), Spot(2, 1, Size.CAR), Spot(3, 1, Size.TRUCK), Spot(3, 2, Size.CAR)]
    for strategy in (Nearest(), BestFit(), SpreadOut()):
        print(f"  {type(strategy).__name__:<9} {Floors(spots, strategy).take(Size.CAR)}")
    floors, taken = Floors(spots, Nearest()), []

    def arrive() -> None:
        try:
            taken.append(floors.take(Size.CAR))
        except LotFull:
            pass

    threads = [threading.Thread(target=arrive) for _ in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(taken) == len(set(taken)) == 4
    floors.release(taken[0])
    try:
        floors.release(taken[0])
    except ValueError:
        print("  releasing a free spot: refused")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. A car arrives?
   The gate calls park(). Under a lock, the lot looks for the smallest free
   size that fits, takes the nearest such spot, creates a ticket with the
   entry time and stores it as active. If nothing fits, it raises LotFull.

2. Two gates, one spot?
   Finding and taking the spot happen under one lock, so the second gate
   sees the spot as already gone.

3. Electric charging?
   Charging is a feature, not a size, so I'd add a set of features to the
   spot and required features to the vehicle. The fit check compares both, and
   the allocation strategy keeps charging spots for cars that need them.

4. Three servers?
   The in-memory lock and heaps no longer work alone. I'd keep the spots in a
   database and claim one with a conditional update, retrying with another
   spot if someone else got it first.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
