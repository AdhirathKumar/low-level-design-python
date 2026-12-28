"""Step 4 of 4: solutions to 3-exercises.md.

Try the exercises first. Run with: uv run python 4-solutions.py
"""

import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass


# ---------------------------------------------------------------------------
# Exercise 1: problems in the original
#   1. hold() takes seats one at a time. If the second is taken, the first
#      stays held although the user got nothing.
#   2. Expired holds never become free by themselves: free_seats() and hold()
#      only look at the status.
#   3. Nobody checks who holds a seat, so another user can confirm it.
#   4. confirm() can fail halfway, leaving some seats booked.
#   5. There's no lock around checking and changing.
#   Also: confirming a seat that was never held raises a KeyError.
# ---------------------------------------------------------------------------
class Show:
    HOLD_SECONDS = 300

    def __init__(self, seats: list[str]) -> None:
        self._seats = set(seats)
        self._booked: dict[str, str] = {}
        self._held: dict[str, tuple[str, float]] = {}  # seat -> (user, expires at)
        self._lock = threading.Lock()

    def _holder(self, seat: str, now: float) -> str | None:
        user, expires_at = self._held.get(seat, (None, 0.0))
        return user if expires_at > now else None

    def _is_free(self, seat: str, now: float) -> bool:
        return seat in self._seats and seat not in self._booked and self._holder(seat, now) is None

    def hold(self, user: str, seats: list[str], now: float) -> bool:
        with self._lock:
            if not all(self._is_free(seat, now) for seat in seats):
                return False
            for seat in seats:
                self._held[seat] = (user, now + self.HOLD_SECONDS)
            return True

    def confirm(self, user: str, seats: list[str], now: float) -> bool:
        with self._lock:
            if not all(self._holder(seat, now) == user for seat in seats):
                return False
            for seat in seats:
                del self._held[seat]
                self._booked[seat] = user
            return True

    def free_seats(self, now: float) -> list[str]:
        with self._lock:
            return sorted(seat for seat in self._seats if self._is_free(seat, now))


# ---------------------------------------------------------------------------
# Exercise 2: ticket rules change one price, order rules see all the prices
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class Ticket:
    seat_type: str
    age: int


@dataclass(frozen=True)
class ShowTime:
    weekday: int
    hour: int


BASE_PRICES = {"regular": 200, "recliner": 450}
TicketRule = Callable[[int, Ticket, ShowTime], int]


def weekend_extra(price: int, ticket: Ticket, show: ShowTime) -> int:
    return price + 50 if show.weekday >= 5 else price


def morning_discount(price: int, ticket: Ticket, show: ShowTime) -> int:
    return price * 80 // 100 if show.hour < 12 else price


def age_discount(price: int, ticket: Ticket, show: ShowTime) -> int:
    if ticket.age < 12:
        return price // 2
    return price * 70 // 100 if ticket.age >= 60 else price


class OrderRule(ABC):
    @abstractmethod
    def discount(self, prices: list[int]) -> int: ...


class GroupDiscount(OrderRule):
    def discount(self, prices: list[int]) -> int:
        total = sum(prices)
        return total - total * 90 // 100 if len(prices) >= 10 else 0


class EveryFifthFree(OrderRule):  # the new rule
    def discount(self, prices: list[int]) -> int:
        return sum(sorted(prices)[:len(prices) // 5])


TICKET_RULES: list[TicketRule] = [weekend_extra, morning_discount, age_discount]


def order_price(tickets: list[Ticket], show: ShowTime, order_rules: list[OrderRule]) -> int:
    prices = []
    for ticket in tickets:
        price = BASE_PRICES[ticket.seat_type]
        for rule in TICKET_RULES:
            price = rule(price, ticket, show)
        prices.append(price)
    return sum(prices) - sum(rule.discount(prices) for rule in order_rules)


# ---------------------------------------------------------------------------
# Exercise 3: best available seats
# ---------------------------------------------------------------------------
Place = tuple[str, int]


def _leaves_gap(row: str, first: int, last: int, size: int, taken: set[Place]) -> bool:
    """Would exactly one free seat be left on either side of the block?"""

    def is_free(number: int) -> bool:
        return 1 <= number <= size and (row, number) not in taken

    left = is_free(first - 1) and not is_free(first - 2)
    right = is_free(last + 1) and not is_free(last + 2)
    return left or right


def best_block(hall: dict[str, int], taken: set[Place], count: int) -> list[Place] | None:
    rows = list(hall)
    ideal_row = (len(rows) - 1) * 2 / 3
    options = []
    for index, row in enumerate(rows):
        size = hall[row]
        for first in range(1, size - count + 2):
            last = first + count - 1
            if any((row, number) in taken for number in range(first, last + 1)):
                continue
            centre = (first + last) / 2
            distance = abs(index - ideal_row) + abs(centre - (size + 1) / 2)
            options.append((_leaves_gap(row, first, last, size, taken), distance, index, first))
    if not options:
        return None
    _, _, index, first = min(options)  # no gap first, then the distance
    return [(rows[index], number) for number in range(first, first + count)]


def best_split(hall: dict[str, int], taken: set[Place], count: int) -> list[list[Place]] | None:
    """Take the largest possible block each time: that uses the fewest blocks."""
    taken, blocks = set(taken), []
    while count > 0:
        for size in range(min(count, max(hall.values())), 0, -1):
            block = best_block(hall, taken, size)
            if block is not None:
                break
        else:
            return None
        blocks.append(block)
        taken |= set(block)
        count -= size
    return blocks


def main() -> None:
    print("Exercise 1: all or none, own holds only")
    show = Show(["A1", "A2"])
    assert show.hold("asha", ["A2"], now=0) and not show.hold("ravi", ["A1", "A2"], now=1)
    assert show.free_seats(now=1) == ["A1"] and not show.confirm("ravi", ["A2"], now=2)
    assert show.free_seats(now=3600) == ["A1", "A2"] and not show.confirm("asha", ["A2"], now=3600)
    assert show.hold("ravi", ["A1", "A2"], now=3600) and show.confirm("ravi", ["A1", "A2"], now=3700)
    print(f"  free in the end: {show.free_seats(now=9999)}")

    print("\nExercise 2: price rules")
    saturday_morning = ShowTime(weekday=5, hour=10)
    assert order_price([Ticket("regular", 30)] * 10, saturday_morning, [GroupDiscount()]) == 200 * 10 * 90 // 100
    mixed = [Ticket("regular", 30), Ticket("recliner", 65), Ticket("regular", 8)] + [Ticket("regular", 30)] * 2
    evening = ShowTime(weekday=2, hour=20)
    print(f"  mixed order: {order_price(mixed, evening, [])}, fifth free: {order_price(mixed, evening, [EveryFifthFree()])}")

    print("\nExercise 3: best available")
    hall = {row: 9 for row in "ABCDEFG"}  # the ideal place is row E, seat 5
    assert best_block(hall, set(), 3) == [("E", 4), ("E", 5), ("E", 6)]
    block = best_block(hall, {("E", 4)}, 2)
    print(f"  2 seats with E4 taken: {block}")
    assert ("E", 6) not in block or ("E", 5) in block  # E5 isn't left alone
    small = {"A": 4, "B": 3}
    assert best_block(small, set(), 5) is None
    print(f"  6 seats in a tiny hall: {best_split(small, set(), 6)}")
    assert best_split(small, set(), 8) is None


# Exercise 4: compare after answering aloud.
MODEL_ANSWERS = """
1. Why a "held" state?
   Paying takes time. Without a hold, either two people pay for one seat, or
   a seat is blocked forever by someone who left. A hold with an end time
   gives the user a fair chance and then frees the seat.

2. How do holds expire without a timer?
   Each hold stores when it ends. Whoever looks at the seat compares that
   with the current time and ignores old holds. A clean-up job is only
   needed to save memory.

3. No double sale on many servers?
   The database is the final judge: a unique constraint on show and seat for
   confirmed bookings. Holds can live in Redis with "set if not exists" and
   an expiry time. If Redis fails, the constraint still protects us.

4. Paid just after the hold expired?
   If the seats are still free, confirm anyway. If not, refund automatically
   and tell the user. To make it rare, I'd extend the hold once when payment
   starts.
"""


if __name__ == "__main__":
    main()
    print("\nExercise 4: model answers")
    print(MODEL_ANSWERS)
