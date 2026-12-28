"""Hotel Booking in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import itertools
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date, timedelta
from enum import Enum


class BookingError(Exception):
    pass


class RoomType(Enum):
    SINGLE = "single"
    DOUBLE = "double"


class Status(Enum):
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked in"
    CHECKED_OUT = "checked out"
    CANCELLED = "cancelled"


@dataclass(frozen=True)
class Stay:
    """Nights from check_in up to, but not including, check_out."""

    check_in: date
    check_out: date

    def __post_init__(self) -> None:
        if self.check_out <= self.check_in:
            raise BookingError("check-out must be after check-in")

    def overlaps(self, other: "Stay") -> bool:
        return self.check_in < other.check_out and other.check_in < self.check_out

    def nights(self) -> list[date]:
        count = (self.check_out - self.check_in).days
        return [self.check_in + timedelta(days=n) for n in range(count)]


@dataclass(frozen=True)
class Room:
    number: int
    type: RoomType


@dataclass
class Booking:
    booking_id: int
    guest: str
    room: Room
    stay: Stay
    price: int
    status: Status = Status.CONFIRMED


class PricingStrategy(ABC):
    @abstractmethod
    def price(self, room_type: RoomType, stay: Stay) -> int: ...


class WeekendPricing(PricingStrategy):
    def __init__(self, base: dict[RoomType, int], weekend_extra: int) -> None:
        self._base = base
        self._extra = weekend_extra

    def price(self, room_type: RoomType, stay: Stay) -> int:
        weekend_nights = sum(night.weekday() in (4, 5) for night in stay.nights())  # Fri, Sat
        return len(stay.nights()) * self._base[room_type] + weekend_nights * self._extra


class Hotel:
    def __init__(self, rooms: list[Room], pricing: PricingStrategy) -> None:
        self._rooms = list(rooms)
        self._pricing = pricing
        self._bookings: dict[int, Booking] = {}
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def _free_rooms(self, room_type: RoomType, stay: Stay) -> list[Room]:
        """The caller must hold the lock."""
        blocked = {
            b.room for b in self._bookings.values()
            if b.status in (Status.CONFIRMED, Status.CHECKED_IN) and b.stay.overlaps(stay)
        }
        return [room for room in self._rooms if room.type is room_type and room not in blocked]

    def available(self, room_type: RoomType, stay: Stay) -> int:
        with self._lock:
            return len(self._free_rooms(room_type, stay))

    def book(self, guest: str, room_type: RoomType, stay: Stay) -> Booking:
        with self._lock:  # search and assign together: earlier results may be old
            free = self._free_rooms(room_type, stay)
            if not free:
                raise BookingError(f"no {room_type.value} room for these dates")
            price = self._pricing.price(room_type, stay)
            booking = Booking(next(self._ids), guest, free[0], stay, price)
            self._bookings[booking.booking_id] = booking
            return booking

    def cancel(self, booking_id: int) -> None:
        self._change(booking_id, Status.CONFIRMED, Status.CANCELLED)

    def check_in(self, booking_id: int, today: date) -> None:
        stay = self._bookings[booking_id].stay
        if not stay.check_in <= today < stay.check_out:
            raise BookingError("not a night of this booking")
        self._change(booking_id, Status.CONFIRMED, Status.CHECKED_IN)

    def check_out(self, booking_id: int) -> None:
        self._change(booking_id, Status.CHECKED_IN, Status.CHECKED_OUT)

    def _change(self, booking_id: int, expected: Status, new: Status) -> None:
        with self._lock:
            booking = self._bookings[booking_id]
            if booking.status is not expected:
                raise BookingError(f"booking is {booking.status.value}")
            booking.status = new


def main() -> None:
    hotel = Hotel(
        [Room(101, RoomType.DOUBLE), Room(102, RoomType.DOUBLE), Room(201, RoomType.SINGLE)],
        WeekendPricing({RoomType.SINGLE: 1000, RoomType.DOUBLE: 1500}, weekend_extra=500),
    )
    thursday = date(2026, 1, 1)
    stay = Stay(thursday, thursday + timedelta(days=3))  # Thu, Fri and Sat nights

    print("Demo 1: same-day changeover is allowed")
    first = hotel.book("Asha", RoomType.SINGLE, stay)
    second = hotel.book("Ravi", RoomType.SINGLE, Stay(stay.check_out, stay.check_out + timedelta(days=1)))
    print(f"  Asha: room {first.room.number}, {first.price}; Ravi: room {second.room.number}, {second.price}")

    print("\nDemo 2: 30 guests at once, 2 double rooms")
    rooms: list[int] = []

    def try_booking() -> None:
        try:
            rooms.append(hotel.book("guest", RoomType.DOUBLE, stay).room.number)
        except BookingError:
            pass

    threads = [threading.Thread(target=try_booking) for _ in range(30)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"  booked: {sorted(rooms)}")

    print("\nDemo 3: cancelling frees the room; the order of steps is enforced")
    hotel.cancel(first.booking_id)
    print(f"  singles free again: {hotel.available(RoomType.SINGLE, stay)}")
    try:
        hotel.check_in(first.booking_id, thursday)
    except BookingError as error:
        print(f"  check in a cancelled booking: refused ({error})")


if __name__ == "__main__":
    main()
