"""Elevator System in Python.

Step 2 of 4. Run with: uv run python 2-example.py
Notes: 1-notes.md · Next: 3-exercises.md
"""

from abc import ABC, abstractmethod
from enum import Enum


class Direction(Enum):
    UP = 1
    DOWN = -1
    IDLE = 0


class Elevator:
    def __init__(self, name: str, floor: int = 0) -> None:
        self.name = name
        self.floor = floor
        self.direction = Direction.IDLE
        self._stops: set[int] = set()

    @property
    def stops(self) -> frozenset[int]:
        return frozenset(self._stops)

    def add_stop(self, floor: int) -> None:
        self._stops.add(floor)

    def step(self) -> str | None:
        """Do one thing: open the doors here, or move one floor."""
        if self.floor in self._stops:
            self._stops.remove(self.floor)
            self.direction = self._next_direction()
            return f"{self.name} opens at {self.floor}"
        self.direction = self._next_direction()
        self.floor += self.direction.value
        return None

    def _next_direction(self) -> Direction:
        above = any(stop > self.floor for stop in self._stops)
        below = any(stop < self.floor for stop in self._stops)
        if self.direction is Direction.UP and above:
            return Direction.UP
        if self.direction is Direction.DOWN and below:
            return Direction.DOWN
        if above:
            return Direction.UP
        return Direction.DOWN if below else Direction.IDLE

    def distance_to(self, floor: int) -> int:
        """Floors travelled before reaching this floor, on the current route."""
        if self.direction is Direction.UP and floor < self.floor:
            top = max(self._stops, default=self.floor)
            return (top - self.floor) + (top - floor)
        if self.direction is Direction.DOWN and floor > self.floor:
            bottom = min(self._stops, default=self.floor)
            return (self.floor - bottom) + (floor - bottom)
        return abs(self.floor - floor)


class DispatchStrategy(ABC):
    @abstractmethod
    def choose(self, elevators: list[Elevator], floor: int) -> Elevator: ...


class ShortestTrip(DispatchStrategy):
    def choose(self, elevators: list[Elevator], floor: int) -> Elevator:
        return min(elevators, key=lambda e: (e.distance_to(floor), len(e.stops)))


class Building:
    def __init__(self, floors: int, elevators: list[Elevator], dispatch: DispatchStrategy) -> None:
        self._floors = floors
        self._elevators = {elevator.name: elevator for elevator in elevators}
        self._dispatch = dispatch

    def call(self, floor: int) -> str:
        """Someone on this floor wants an elevator."""
        self._check(floor)
        elevator = self._dispatch.choose(list(self._elevators.values()), floor)
        elevator.add_stop(floor)
        return elevator.name

    def select(self, name: str, floor: int) -> None:
        """Someone inside an elevator presses a floor."""
        self._check(floor)
        self._elevators[name].add_stop(floor)

    def _check(self, floor: int) -> None:
        if not 0 <= floor < self._floors:
            raise ValueError(f"there is no floor {floor}")

    def run(self) -> list[str]:
        """Step until every stop has been served."""
        events: list[str] = []
        while any(elevator.stops for elevator in self._elevators.values()):
            for elevator in self._elevators.values():
                if (event := elevator.step()) is not None:
                    events.append(event)
        return events


def main() -> None:
    print("Demo 1: SCAN serves stops on the way, then turns")
    a = Elevator("A", floor=4)
    building = Building(10, [a], ShortestTrip())
    a.direction = Direction.UP
    for floor in (1, 7, 3, 5):
        building.select("A", floor)
    print(f"  pressed 1, 7, 3, 5 from floor 4 going up: {building.run()}")

    print("\nDemo 2: the nearest elevator isn't always the best")
    going_up, idle = Elevator("A", floor=5), Elevator("B", floor=0)
    building = Building(10, [going_up, idle], ShortestTrip())
    building.select("A", 9)
    going_up.step()
    print(f"  A is at {going_up.floor} heading for 9, B waits at {idle.floor}")
    print(f"  floor 4 calls: {building.call(4)} comes")
    print(f"  floor 8 calls: {building.call(8)} comes")

    print("\nDemo 3: invalid floors are refused")
    try:
        building.call(42)
    except ValueError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()
