"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import threading
from collections import defaultdict
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. <= treats the check-out day as occupied, so 7 to 9 is refused after a
#      stay from 5 to 7.
#   2. It only checks whether the new start or end is inside an existing stay.
#      A longer stay around it, 4 to 8, isn't noticed: a double booking.
#   3. start >= end is accepted.
#   4. cancel() removes from the list while looping, so one of two bookings in
#      a row survives. It also cancels by guest, not by booking.
#   5. book() returns None when the hotel is full.
#   Also: nothing makes check and book one step.
# ---------------------------------------------------------------------------
class NoRoom(Exception):
    pass


@dataclass(frozen=True)
class Stay:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.end <= self.start:
            raise ValueError("the end must be after the start")

    def overlaps(self, other: "Stay") -> bool:
        return self.start < other.end and other.start < self.end


class Hotel:
    def __init__(self, rooms: list[int]) -> None:
        self._rooms = list(rooms)
        self._bookings: dict[int, tuple[int, str, Stay]] = {}
        self._next_id = 1
        self._lock = threading.Lock()

    def book(self, guest: str, stay: Stay) -> tuple[int, int]:
        with self._lock:
            for room in self._rooms:
                if not any(r == room and s.overlaps(stay) for r, _, s in self._bookings.values()):
                    booking_id, self._next_id = self._next_id, self._next_id + 1
                    self._bookings[booking_id] = (room, guest, stay)
                    return booking_id, room
            raise NoRoom

    def cancel(self, booking_id: int) -> None:
        with self._lock:
            del self._bookings[booking_id]


# ---------------------------------------------------------------------------
# Exercise 2: cancellation policies as data
# ---------------------------------------------------------------------------
class CancellationPolicy:
    def __init__(self, steps: list[tuple[int, int]], otherwise: int) -> None:
        days = [d for d, _ in steps]
        if days != sorted(set(days), reverse=True):
            raise ValueError("steps must go from many days to few")
        if any(not 0 <= percent <= 100 for percent in [*(p for _, p in steps), otherwise]):
            raise ValueError("percentages must be from 0 to 100")
        self._steps = list(steps)
        self._otherwise = otherwise

    def refund(self, price: int, days_before: int) -> int:
        percent = next((p for days, p in self._steps if days_before >= days), self._otherwise)
        return price * percent // 100

    def describe(self) -> str:
        if not self._steps:
            return f"{self._otherwise}%"
        parts = [f"{p}% until {d} day{'s' if d != 1 else ''} before" for d, p in self._steps]
        return ", ".join(parts) + f", then {self._otherwise}%"


POLICIES = {
    "flexible": CancellationPolicy([(1, 100)], otherwise=50),
    "moderate": CancellationPolicy([(5, 100), (1, 50)], otherwise=0),
    "non_refundable": CancellationPolicy([], otherwise=0),
}


# ---------------------------------------------------------------------------
# Exercise 3: count rooms per type and night
# ---------------------------------------------------------------------------
class Inventory:
    def __init__(self, rooms: dict[str, int]) -> None:
        self._total = dict(rooms)
        self._reserved: defaultdict[tuple[str, int], int] = defaultdict(int)
        self._lock = threading.Lock()

    def _free(self, kind: str, start: int, end: int) -> int:
        """The caller must hold the lock."""
        if end <= start:
            raise ValueError("the end must be after the start")
        busiest = max(self._reserved.get((kind, night), 0) for night in range(start, end))
        return self._total[kind] - busiest

    def free(self, kind: str, start: int, end: int) -> int:
        with self._lock:
            return self._free(kind, start, end)

    def reserve(self, kind: str, start: int, end: int) -> None:
        with self._lock:
            if self._free(kind, start, end) == 0:
                raise NoRoom(kind)
            for night in range(start, end):
                self._reserved[(kind, night)] += 1

    def release(self, kind: str, start: int, end: int) -> None:
        with self._lock:
            if any(self._reserved.get((kind, night), 0) == 0 for night in range(start, end)):
                raise ValueError("these nights weren't reserved")
            for night in range(start, end):
                self._reserved[(kind, night)] -= 1

    def first_available(self, kind: str, nights: int, start: int, search_days: int) -> int | None:
        with self._lock:
            for day in range(start, start + search_days):
                if self._free(kind, day, day + nights) > 0:
                    return day
            return None


def main() -> None:
    print("Exercise 1: overlaps done right")
    hotel = Hotel([1])
    booking_id, _ = hotel.book("asha", Stay(5, 7))
    hotel.book("ravi", Stay(7, 9))
    for stay in (Stay(4, 8), Stay(6, 7)):
        try:
            hotel.book("mira", stay)
        except NoRoom:
            print(f"  {stay}: no room")
    hotel.cancel(booking_id)
    hotel.book("mira", Stay(5, 7))
    try:
        Stay(9, 3)
    except ValueError as error:
        print(f"  Stay(9, 3): {error}")

    print("\nExercise 2: policies")
    assert [POLICIES["flexible"].refund(1000, d) for d in (1, 0)] == [1000, 500]
    assert [POLICIES["moderate"].refund(1000, d) for d in (9, 5, 4, 0)] == [1000, 1000, 500, 0]
    for name, policy in POLICIES.items():
        print(f"  {name}: {policy.describe()}")
    try:
        CancellationPolicy([(1, 50), (5, 100)], otherwise=0)
    except ValueError as error:
        print(f"  refused: {error}")

    print("\nExercise 3: availability by night")
    inventory, granted = Inventory({"double": 2}), []

    def reserve() -> None:
        try:
            inventory.reserve("double", 10, 13)
            granted.append(True)
        except NoRoom:
            pass

    threads = [threading.Thread(target=reserve) for _ in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(granted) == 2 and inventory.free("double", 12, 15) == 0
    assert inventory.free("double", 13, 15) == 2
    assert inventory.first_available("double", nights=2, start=9, search_days=10) == 13
    assert inventory.first_available("double", nights=2, start=9, search_days=3) is None
    inventory.release("double", 10, 13)
    assert inventory.free("double", 10, 13) == 1
    print(f"  {len(granted)} of 20 got a room; after one release: 1 free")


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. When do two ranges overlap?
   When each starts before the other ends: a.start < b.end and b.start <
   a.end. With the end day not included, a stay ending on the 3rd and one
   starting on the 3rd don't overlap.

2. How do you prevent double booking?
   On one server, search and assign inside one lock. On many, let the
   database enforce it: an exclusion constraint on room and date range, or a
   row lock on the room while checking.

3. Assign at booking or check-in?
   At booking it's simple, and guests can know their room. At check-in the
   hotel can shuffle rooms and fill gaps, but must count free rooms per type
   and night instead. Large hotels do the second.

4. Ten minutes between search and booking?
   The room may be gone or the price may have changed. book() checks again
   and refuses if needed. For a better experience, I'd hold the room for a
   few minutes once the guest starts paying.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
