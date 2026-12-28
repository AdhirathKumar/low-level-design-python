"""Ride Sharing (Uber) in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

import itertools
import math
import threading
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum


class RideError(Exception):
    pass


@dataclass(frozen=True)
class Location:
    x: float
    y: float

    def distance(self, other: "Location") -> float:
        return math.dist((self.x, self.y), (other.x, other.y))


class Driver:
    def __init__(self, name: str, location: Location, rating: float = 5.0) -> None:
        self.name = name
        self.location = location
        self.rating = rating
        self._available = True
        self._lock = threading.Lock()

    @property
    def available(self) -> bool:
        return self._available

    def try_reserve(self) -> bool:
        """Check and take in one step, so only one rider can win."""
        with self._lock:
            if not self._available:
                return False
            self._available = False
            return True

    def release(self) -> None:
        with self._lock:
            self._available = True


class Status(Enum):
    REQUESTED = "requested"
    ACCEPTED = "accepted"
    STARTED = "started"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Trip:
    _ALLOWED = {
        Status.REQUESTED: {Status.ACCEPTED, Status.CANCELLED},
        Status.ACCEPTED: {Status.STARTED, Status.CANCELLED},
        Status.STARTED: {Status.COMPLETED},
        Status.COMPLETED: set(),
        Status.CANCELLED: set(),
    }

    def __init__(self, trip_id: int, rider: str, start: Location, end: Location, fare: int) -> None:
        self.trip_id = trip_id
        self.rider = rider
        self.start = start
        self.end = end
        self.fare = fare
        self.driver: Driver | None = None
        self._status = Status.REQUESTED

    @property
    def status(self) -> Status:
        return self._status

    def move_to(self, status: Status) -> None:
        if status not in self._ALLOWED[self._status]:
            raise RideError(f"can't go from {self._status.value} to {status.value}")
        self._status = status


class MatchingStrategy(ABC):
    @abstractmethod
    def rank(self, drivers: list[Driver], pickup: Location) -> list[Driver]: ...


class NearestFirst(MatchingStrategy):
    def rank(self, drivers: list[Driver], pickup: Location) -> list[Driver]:
        return sorted(drivers, key=lambda d: d.location.distance(pickup))


class FareStrategy(ABC):
    @abstractmethod
    def fare(self, start: Location, end: Location) -> int: ...


class DistanceFare(FareStrategy):
    def __init__(self, base: int, per_km: int) -> None:
        self._base, self._per_km = base, per_km

    def fare(self, start: Location, end: Location) -> int:
        return self._base + round(start.distance(end) * self._per_km)


class Surge(FareStrategy):
    def __init__(self, inner: FareStrategy, percent: int) -> None:
        self._inner, self._percent = inner, percent

    def fare(self, start: Location, end: Location) -> int:
        return self._inner.fare(start, end) * self._percent // 100


class RideService:
    def __init__(self, matching: MatchingStrategy, fares: FareStrategy) -> None:
        self._matching = matching
        self.fares = fares
        self._drivers: list[Driver] = []
        self._listeners: list[Callable[[Trip], None]] = []
        self._ids = itertools.count(1)

    def add_driver(self, driver: Driver) -> None:
        self._drivers.append(driver)

    def subscribe(self, listener: Callable[[Trip], None]) -> None:
        self._listeners.append(listener)

    def request(
        self, rider: str, start: Location, end: Location, accepts: Callable[[Driver], bool] = lambda d: True
    ) -> Trip:
        """accepts stands for asking the driver."""
        trip = Trip(next(self._ids), rider, start, end, self.fares.fare(start, end))
        available = [driver for driver in self._drivers if driver.available]
        for driver in self._matching.rank(available, start):
            if not driver.try_reserve():
                continue  # another rider was faster
            if accepts(driver):
                trip.driver = driver
                self._change(trip, Status.ACCEPTED)
                return trip
            driver.release()
        trip.move_to(Status.CANCELLED)
        raise RideError("no driver available")

    def start(self, trip: Trip) -> None:
        self._change(trip, Status.STARTED)

    def complete(self, trip: Trip) -> None:
        self._change(trip, Status.COMPLETED)
        trip.driver.location = trip.end
        trip.driver.release()

    def cancel(self, trip: Trip) -> None:
        self._change(trip, Status.CANCELLED)
        if trip.driver is not None:
            trip.driver.release()

    def _change(self, trip: Trip, status: Status) -> None:
        trip.move_to(status)
        for listener in self._listeners:
            listener(trip)


def main() -> None:
    service = RideService(NearestFirst(), DistanceFare(base=50, per_km=10))
    near, far = Driver("near", Location(1, 0)), Driver("far", Location(5, 0))
    service.add_driver(far)
    service.add_driver(near)
    service.subscribe(lambda trip: print(f"  [trip {trip.trip_id}] {trip.status.value} with {trip.driver.name}"))
    home, office = Location(0, 0), Location(3, 4)

    print("Demo 1: a complete trip")
    trip = service.request("asha", home, office)
    print(f"  fare {trip.fare}")
    service.start(trip)
    service.complete(trip)
    try:
        service.cancel(trip)
    except RideError as error:
        print(f"  cancel now: {error}")

    print("\nDemo 2: a driver declines, surge pricing")
    service.fares = Surge(service.fares, percent=150)
    trip = service.request("ravi", home, office, accepts=lambda driver: driver.name != "far")
    print(f"  fare {trip.fare}, 'far' is free again: {far.available}")
    service.cancel(trip)

    print("\nDemo 3: 20 riders at once, 2 drivers")
    quiet, matched = RideService(NearestFirst(), DistanceFare(50, 10)), []
    for driver in (near, far):
        quiet.add_driver(driver)

    def ride(number: int) -> None:
        try:
            matched.append(quiet.request(f"rider-{number}", home, office).driver.name)
        except RideError:
            pass

    threads = [threading.Thread(target=ride, args=(n,)) for n in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    print(f"  matched: {sorted(matched)}")


if __name__ == "__main__":
    main()
