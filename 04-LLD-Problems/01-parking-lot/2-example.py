"""Parking Lot in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import heapq
import itertools
import math
import threading
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import IntEnum


class Size(IntEnum):
    BIKE = 1
    CAR = 2
    TRUCK = 3


class LotFull(Exception):
    pass


class InvalidTicket(Exception):
    pass


@dataclass(frozen=True)
class Vehicle:
    number: str
    size: Size


@dataclass(frozen=True, order=True)
class Spot:
    floor: int  # ordering by floor, then number, means "nearest first"
    number: int
    size: Size


@dataclass(frozen=True)
class Ticket:
    ticket_id: int
    vehicle: Vehicle
    spot: Spot
    entered: datetime


class PricingStrategy(ABC):
    @abstractmethod
    def fee(self, size: Size, stay: timedelta) -> int: ...


class HourlyPricing(PricingStrategy):
    def __init__(self, rates: dict[Size, int]) -> None:
        self._rates = rates

    def fee(self, size: Size, stay: timedelta) -> int:
        started_hours = max(1, math.ceil(stay / timedelta(hours=1)))
        return started_hours * self._rates[size]


class ParkingLot:
    def __init__(self, spots: list[Spot], pricing: PricingStrategy) -> None:
        self._pricing = pricing
        self._free: dict[Size, list[Spot]] = {size: [] for size in Size}
        for spot in spots:
            heapq.heappush(self._free[spot.size], spot)
        self._active: dict[int, Ticket] = {}
        self._parked: set[str] = set()
        self._ids = itertools.count(1)
        self._lock = threading.Lock()

    def park(self, vehicle: Vehicle, now: datetime) -> Ticket:
        with self._lock:  # finding and taking a spot must be one step
            if vehicle.number in self._parked:
                raise ValueError(f"{vehicle.number} is already parked")
            spot = self._take_spot(vehicle.size)
            ticket = Ticket(next(self._ids), vehicle, spot, now)
            self._active[ticket.ticket_id] = ticket
            self._parked.add(vehicle.number)
            return ticket

    def _take_spot(self, size: Size) -> Spot:
        for candidate in Size:  # smallest size first
            if candidate >= size and self._free[candidate]:
                return heapq.heappop(self._free[candidate])
        raise LotFull(f"no spot for a {size.name.lower()}")

    def leave(self, ticket_id: int, now: datetime) -> int:
        with self._lock:
            ticket = self._active.pop(ticket_id, None)
            if ticket is None:
                raise InvalidTicket(ticket_id)
            self._parked.remove(ticket.vehicle.number)
            heapq.heappush(self._free[ticket.spot.size], ticket.spot)
        return self._pricing.fee(ticket.vehicle.size, now - ticket.entered)

    def free_spots(self) -> dict[str, int]:
        with self._lock:
            return {size.name: len(spots) for size, spots in self._free.items()}


def main() -> None:
    spots = [Spot(1, 1, Size.BIKE), Spot(1, 2, Size.CAR), Spot(2, 1, Size.CAR), Spot(2, 2, Size.TRUCK)]
    lot = ParkingLot(spots, HourlyPricing({Size.BIKE: 10, Size.CAR: 30, Size.TRUCK: 80}))
    nine = datetime(2026, 1, 1, 9, 0)

    print("Demo 1: the smallest spot that fits, nearest first")
    bike = lot.park(Vehicle("B-1", Size.BIKE), nine)
    second_bike = lot.park(Vehicle("B-2", Size.BIKE), nine)
    print(f"  first bike:  {bike.spot}")
    print(f"  second bike: {second_bike.spot}  <- no bike spot left")

    print("\nDemo 2: fees per started hour")
    print(f"  2 h 10 min on a bike: {lot.leave(bike.ticket_id, nine + timedelta(hours=2, minutes=10))}")
    try:
        lot.leave(bike.ticket_id, nine)
    except InvalidTicket as error:
        print(f"  using ticket {error} again: refused")

    print("\nDemo 3: 20 cars, several gates, 2 spots that fit")
    parked: list[str] = []

    def arrive(number: int) -> None:
        try:
            parked.append(str(lot.park(Vehicle(f"C-{number}", Size.CAR), nine).spot))
        except LotFull:
            pass

    gates = [threading.Thread(target=arrive, args=(n,)) for n in range(20)]
    for gate in gates:
        gate.start()
    for gate in gates:
        gate.join()
    print(f"  parked: {len(parked)}, different spots: {len(set(parked))}, free: {lot.free_spots()}")


if __name__ == "__main__":
    main()
