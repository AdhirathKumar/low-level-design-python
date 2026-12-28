"""Movie Ticket Booking in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import itertools
import threading
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


class BookingError(Exception):
    pass


class SeatType(Enum):
    REGULAR = 200
    RECLINER = 450


@dataclass(frozen=True, order=True)
class Seat:
    row: str
    number: int

    def __str__(self) -> str:
        return f"{self.row}{self.number}"


@dataclass(frozen=True)
class Hold:
    hold_id: int
    user: str
    seats: frozenset[Seat]
    expires_at: float


@dataclass(frozen=True)
class Booking:
    user: str
    seats: frozenset[Seat]
    price: int


class Show:
    """Owns the status of its seats. All changes happen under its lock."""

    HOLD_SECONDS = 300

    def __init__(self, film: str, seats: dict[Seat, SeatType]) -> None:
        self.film = film
        self._seats = seats
        self._held: dict[Seat, Hold] = {}
        self._booked: dict[Seat, Booking] = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def _is_free(self, seat: Seat, now: float) -> bool:
        if seat in self._booked:
            return False
        hold = self._held.get(seat)
        return hold is None or hold.expires_at <= now  # an old hold doesn't count

    def free_seats(self, now: float) -> list[Seat]:
        with self._lock:
            return sorted(seat for seat in self._seats if self._is_free(seat, now))

    def hold(self, user: str, seats: set[Seat], now: float) -> Hold:
        if not seats or not seats <= self._seats.keys():
            raise BookingError("choose seats of this show")
        with self._lock:  # check all seats, then take all of them
            taken = sorted(seat for seat in seats if not self._is_free(seat, now))
            if taken:
                raise BookingError(f"already taken: {', '.join(map(str, taken))}")
            hold = Hold(next(self._ids), user, frozenset(seats), now + self.HOLD_SECONDS)
            self._held.update(dict.fromkeys(seats, hold))
            return hold

    def confirm(self, hold: Hold, now: float) -> Booking:
        with self._lock:
            self._check_valid(hold, now)
            booking = Booking(hold.user, hold.seats, self.price(hold.seats))
            for seat in hold.seats:
                del self._held[seat]
                self._booked[seat] = booking
            return booking

    def release(self, hold: Hold) -> None:
        with self._lock:
            for seat in hold.seats:
                if self._held.get(seat) is hold:  # it may be someone else's by now
                    del self._held[seat]

    def _check_valid(self, hold: Hold, now: float) -> None:
        if hold.expires_at <= now or any(self._held.get(seat) is not hold for seat in hold.seats):
            raise BookingError("the hold has expired")

    def price(self, seats: frozenset[Seat]) -> int:
        return sum(self._seats[seat].value for seat in seats)


class BookingService:
    def __init__(self, pay: Callable[[str, int], bool], clock: Callable[[], float]) -> None:
        self._pay = pay
        self._clock = clock

    def book(self, show: Show, user: str, seats: set[Seat]) -> Booking:
        hold = show.hold(user, seats, self._clock())
        if not self._pay(user, show.price(hold.seats)):  # slow, and not under a lock
            show.release(hold)
            raise BookingError("payment failed")
        return show.confirm(hold, self._clock())


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def main() -> None:
    seats = {Seat("A", n): SeatType.REGULAR for n in range(1, 5)} | {Seat("B", 1): SeatType.RECLINER}
    show, clock = Show("Metropolis", seats), FakeClock()
    a1, a2, b1 = Seat("A", 1), Seat("A", 2), Seat("B", 1)

    print("Demo 1: book, and a failed payment frees the seats")
    booking = BookingService(lambda user, amount: True, clock).book(show, "asha", {a1, b1})
    print(f"  asha pays {booking.price}")
    try:
        BookingService(lambda user, amount: False, clock).book(show, "ravi", {a2})
    except BookingError as error:
        print(f"  ravi: {error}; free: {[str(seat) for seat in show.free_seats(clock.now)]}")

    print("\nDemo 2: all or none, and holds that run out")
    hold = show.hold("mira", {a2}, clock.now)
    try:
        show.hold("dev", {a2, Seat("A", 3)}, clock.now)
    except BookingError as error:
        print(f"  dev: {error}")
    clock.now += 301
    show.hold("dev", {a2}, clock.now)
    try:
        show.confirm(hold, clock.now)
    except BookingError as error:
        print(f"  mira pays too late: {error}")

    print("\nDemo 3: 50 users want the same two seats")
    winners: list[str] = []
    service = BookingService(lambda user, amount: True, clock)

    def attempt(user: str) -> None:
        try:
            service.book(show, user, {Seat("A", 3), Seat("A", 4)})
            winners.append(user)
        except BookingError:
            pass

    threads = [threading.Thread(target=attempt, args=(f"user-{n}",)) for n in range(50)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"  bookings made: {len(winners)}")


if __name__ == "__main__":
    main()
